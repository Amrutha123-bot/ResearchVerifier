import base64
from uuid import uuid5, NAMESPACE_URL

import pytest
from sqlalchemy.orm import sessionmaker

from common.models import (
    Document,
    OutboxEvent,
    PendingAction,
    PendingActionStatus,
    Claim,
    ClaimStatus,
    ContentType,
    Evidence,
    EvidenceClassification,
    EvalScore,
    Feedback,
    InputType,
    SourceType,
    Submission,
    SubmissionStatus,
    Verdict,
    VerdictLabel,
    KafkaOutboxEvent,
)
from services.mcp_server.executor import execute_approved_action


def make_session_factory(db_session):
    return sessionmaker(
        bind=db_session.connection(),
        join_transaction_mode="create_savepoint",
    )


def make_approved_action(db_session):
    action = PendingAction(
        tool_name="add_document",
        payload={
            "filename": "test.pdf",
            "content_base64": base64.b64encode(
                b"%PDF-1.4\nminimal test PDF"
            ).decode("ascii"),
        },
        status=PendingActionStatus.approved,
        requested_by="mcp-client",
    )
    db_session.add(action)
    db_session.commit()
    return action


def test_execute_approved_add_document(db_session, monkeypatch, tmp_path):
    monkeypatch.setattr(
        "services.mcp_server.executor.UPLOAD_DIR",
        tmp_path,
    )
    action = make_approved_action(db_session)

    result = execute_approved_action(
        str(action.id),
        session_factory=make_session_factory(db_session),
    )

    document_id = uuid5(NAMESPACE_URL, f"mcp-action:{action.id}")
    document = db_session.get(Document, document_id)
    events = (
        db_session.query(OutboxEvent)
        .filter(OutboxEvent.aggregate_id == document_id)
        .all()
    )

    assert result["execution_status"] == "succeeded"
    assert document is not None
    assert document.status == "queued"
    assert len(events) == 1
    assert events[0].event_type == "document.ingestion.requested"
    assert (tmp_path / f"{document_id}.pdf").exists()


def test_repeated_execution_does_not_duplicate_records(
    db_session, monkeypatch, tmp_path
):
    monkeypatch.setattr(
        "services.mcp_server.executor.UPLOAD_DIR",
        tmp_path,
    )
    action = make_approved_action(db_session)
    factory = make_session_factory(db_session)

    first = execute_approved_action(str(action.id), session_factory=factory)
    second = execute_approved_action(str(action.id), session_factory=factory)

    document_id = uuid5(NAMESPACE_URL, f"mcp-action:{action.id}")

    assert first["execution_status"] == "succeeded"
    assert second["execution_status"] == "succeeded"
    assert second["message"] == "Action was already executed."
    assert db_session.query(Document).filter(
        Document.id == document_id
    ).count() == 1
    assert db_session.query(OutboxEvent).filter(
        OutboxEvent.aggregate_id == document_id
    ).count() == 1


@pytest.mark.parametrize(
    "action_status",
    [
        PendingActionStatus.pending,
        PendingActionStatus.rejected,
    ],
)
def test_unapproved_action_cannot_execute(db_session, action_status):
    action = PendingAction(
        tool_name="add_document",
        payload={},
        status=action_status,
        requested_by="mcp-client",
    )
    db_session.add(action)
    db_session.commit()

    with pytest.raises(ValueError, match="Only approved actions"):
        execute_approved_action(
            str(action.id),
            session_factory=make_session_factory(db_session),
        )

from datetime import timedelta
from uuid import uuid4

from common.models import utc_now


def make_approved_delete_action(db_session, document_id):
    action = PendingAction(
        tool_name="delete_document",
        payload={"document_id": str(document_id)},
        status=PendingActionStatus.approved,
        requested_by="mcp-client",
    )
    db_session.add(action)
    db_session.commit()
    return action


def test_execute_approved_delete_document(
    db_session, monkeypatch, tmp_path
):
    monkeypatch.setattr(
        "services.mcp_server.executor.UPLOAD_DIR",
        tmp_path,
    )
    monkeypatch.setattr(
        "services.mcp_server.executor.delete_document_vectors",
        lambda document_id: None,
    )

    document_id = uuid4()
    pdf_path = tmp_path / f"{document_id}.pdf"
    pdf_path.write_bytes(b"%PDF-1.4 test")

    document = Document(
        id=document_id,
        filename="test.pdf",
        mime_type="application/pdf",
        status="indexed",
    )
    db_session.add(document)

    event = OutboxEvent(
        event_type="document.ingestion.requested",
        aggregate_id=document_id,
        payload={"document_id": str(document_id)},
        status="pending",
    )
    db_session.add(event)

    action = make_approved_delete_action(db_session, document_id)

    result = execute_approved_action(
        str(action.id),
        session_factory=make_session_factory(db_session),
    )

    assert result["execution_status"] == "succeeded"
    assert result["result"]["status"] == "deleted"
    assert db_session.query(Document).filter(
        Document.id == document_id
    ).count() == 0
    assert not pdf_path.exists()
    assert event.status == "cancelled"


def test_delete_document_refuses_active_lease(
    db_session, monkeypatch, tmp_path
):
    monkeypatch.setattr(
        "services.mcp_server.executor.UPLOAD_DIR",
        tmp_path,
    )
    monkeypatch.setattr(
        "services.mcp_server.executor.delete_document_vectors",
        lambda document_id: None,
    )

    document_id = uuid4()
    document = Document(
        id=document_id,
        filename="active.pdf",
        mime_type="application/pdf",
        status="indexing",
        processing_lease_expires_at=utc_now() + timedelta(minutes=5),
    )
    db_session.add(document)
    action = make_approved_delete_action(db_session, document_id)

    with pytest.raises(ValueError, match="worker lease is active"):
        execute_approved_action(
            str(action.id),
            session_factory=make_session_factory(db_session),
        )

    assert db_session.query(Document).filter(
        Document.id == document_id
    ).count() == 1


def test_delete_document_preserves_verification_history(
    db_session, monkeypatch, tmp_path
):
    monkeypatch.setattr(
        "services.mcp_server.executor.UPLOAD_DIR",
        tmp_path,
    )
    monkeypatch.setattr(
        "services.mcp_server.executor.delete_document_vectors",
        lambda document_id: None,
    )

    document_id = uuid4()
    document = Document(
        id=document_id,
        filename="history.pdf",
        mime_type="application/pdf",
        status="indexed",
    )

    submission = Submission(
        input_type=InputType.pdf,
        input_text="Test submission",
        document_id=document_id,
        status=SubmissionStatus.completed,
    )
    db_session.add_all([document, submission])
    db_session.flush()

    claim = Claim(
        submission_id=submission.id,
        text="The test claim",
        status=ClaimStatus.done,
    )
    db_session.add(claim)
    db_session.flush()

    verdict = Verdict(
        claim_id=claim.id,
        label=VerdictLabel.supported,
        explanation="Existing verification result",
        confidence=0.95,
    )
    db_session.add(verdict)
    db_session.flush()

    evidence = Evidence(
        verdict_id=verdict.id,
        source_type=SourceType.document,
        content_type=ContentType.full_text,
        classification=EvidenceClassification.supports,
        snippet="Supporting evidence",
    )
    score = EvalScore(
        verdict_id=verdict.id,
        faithfulness=0.9,
        context_precision=0.85,
        judge_model="test-judge",
    )
    feedback = Feedback(
        verdict_id=verdict.id,
        rating=5,
        comment="Useful result",
    )
    db_session.add_all([evidence, score, feedback])
    db_session.commit()

    action = make_approved_delete_action(db_session, document_id)

    result = execute_approved_action(
        str(action.id),
        session_factory=make_session_factory(db_session),
    )

    db_session.expire_all()

    assert result["execution_status"] == "succeeded"
    assert db_session.get(Document, document_id) is None

    preserved_submission = db_session.get(Submission, submission.id)
    assert preserved_submission is not None
    assert preserved_submission.document_id is None

    assert db_session.get(Claim, claim.id) is not None
    assert db_session.get(Verdict, verdict.id) is not None
    assert db_session.get(Evidence, evidence.id) is not None
    assert db_session.get(EvalScore, score.id) is not None
    assert db_session.get(Feedback, feedback.id) is not None

def make_approved_correction_action(db_session, claim_id):
    action = PendingAction(
        tool_name="correct_verdict",
        payload={
            "claim_id": str(claim_id),
            "label": "refuted",
            "explanation": "Manual correction after review.",
        },
        status=PendingActionStatus.approved,
        requested_by="mcp-client",
    )
    db_session.add(action)
    db_session.commit()
    return action


def test_execute_approved_correct_verdict(db_session):
    submission = Submission(
        input_type=InputType.text,
        input_text="Test submission",
        status=SubmissionStatus.queued,
    )
    db_session.add(submission)
    db_session.flush()

    claim = Claim(
        submission_id=submission.id,
        text="Test claim",
        status=ClaimStatus.draft,
    )
    db_session.add(claim)
    db_session.flush()

    original = Verdict(
        claim_id=claim.id,
        label=VerdictLabel.supported,
        explanation="Original verdict.",
        confidence=0.8,
    )
    db_session.add(original)
    db_session.commit()

    action = make_approved_correction_action(db_session, claim.id)

    result = execute_approved_action(
        str(action.id),
        session_factory=make_session_factory(db_session),
    )

    verdicts = (
        db_session.query(Verdict)
        .filter(Verdict.claim_id == claim.id)
        .order_by(Verdict.created_at)
        .all()
    )
    kafka_events = (
        db_session.query(KafkaOutboxEvent)
        .filter(KafkaOutboxEvent.aggregate_id == claim.id)
        .all()
    )
    evaluation_events = (
        db_session.query(OutboxEvent)
        .filter(
            OutboxEvent.event_type == "verdict.evaluation.requested",
            OutboxEvent.aggregate_id == verdicts[1].id,
        )
        .all()
    )

    assert result["execution_status"] == "succeeded"
    assert result["result"]["label"] == "refuted"
    assert len(verdicts) == 2
    assert verdicts[0].id == original.id
    assert verdicts[1].label == VerdictLabel.refuted
    assert len(kafka_events) == 1
    assert kafka_events[0].topic == "verdict.issued"
    assert len(evaluation_events) == 1


def test_correct_verdict_rejects_invalid_claim_id(db_session):
    action = PendingAction(
        tool_name="correct_verdict",
        payload={
            "claim_id": "invalid",
            "label": "refuted",
            "explanation": "Correction.",
        },
        status=PendingActionStatus.approved,
        requested_by="mcp-client",
    )
    db_session.add(action)
    db_session.commit()

    with pytest.raises(ValueError, match="invalid claim ID"):
        execute_approved_action(
            str(action.id),
            session_factory=make_session_factory(db_session),
        )
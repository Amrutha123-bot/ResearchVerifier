import uuid
from datetime import datetime, timezone

import pytest
from sqlalchemy.exc import IntegrityError

from common.models import (
    Submission,
    Document,
    Chunk,
    Claim,
    Verdict,
    Evidence,
    EvalScore,
    Feedback,
    PendingAction,
    InputType,
    SubmissionStatus,
    ClaimStatus,
    VerdictLabel,
    EvidenceClassification,
    SourceType,
    ContentType,
    PendingActionStatus,
)


def test_submission_creation(db_session):
    submission = Submission(
        input_type=InputType.text,
        input_text="Test claim text",
        status=SubmissionStatus.queued,
    )
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    assert submission.id is not None
    assert isinstance(submission.id, uuid.UUID)
    assert submission.input_type == InputType.text
    assert submission.input_text == "Test claim text"
    assert submission.status == SubmissionStatus.queued
    assert submission.created_at is not None
    assert submission.updated_at is not None
    assert submission.created_at.tzinfo == timezone.utc
    assert submission.updated_at.tzinfo == timezone.utc


def test_submission_pdf_with_existing_document(db_session):
    doc = Document(filename="test.pdf", mime_type="application/pdf", pages=5)
    db_session.add(doc)
    db_session.commit()
    db_session.refresh(doc)

    submission = Submission(
        input_type=InputType.pdf,
        document_id=doc.id,
        status=SubmissionStatus.queued,
    )
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)
    assert submission.input_type == InputType.pdf
    assert submission.document_id == doc.id


def test_document_creation(db_session):
    doc = Document(
        filename="test.pdf",
        mime_type="application/pdf",
        pages=10,
    )
    db_session.add(doc)
    db_session.commit()
    db_session.refresh(doc)

    assert doc.id is not None
    assert doc.filename == "test.pdf"
    assert doc.mime_type == "application/pdf"
    assert doc.pages == 10
    assert doc.status == "uploaded"
    assert doc.created_at.tzinfo == timezone.utc


def test_chunk_creation_and_unique_constraint(db_session):
    doc = Document(filename="test.pdf", mime_type="application/pdf", pages=10)
    db_session.add(doc)
    db_session.commit()
    db_session.refresh(doc)

    chunk1 = Chunk(document_id=doc.id, page=1, chunk_index=0, text="Chunk 1")
    chunk2 = Chunk(document_id=doc.id, page=1, chunk_index=1, text="Chunk 2")
    db_session.add_all([chunk1, chunk2])
    db_session.commit()

    assert chunk1.id is not None
    assert chunk2.id is not None
    assert chunk1.document_id == doc.id

    # Test unique constraint on (document_id, page, chunk_index)
    duplicate_chunk = Chunk(document_id=doc.id, page=1, chunk_index=0, text="Duplicate")
    db_session.add(duplicate_chunk)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_claim_creation_and_status_default(db_session):
    submission = Submission(input_type=InputType.text, input_text="Test")
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    claim = Claim(submission_id=submission.id, text="Test claim")
    db_session.add(claim)
    db_session.commit()
    db_session.refresh(claim)

    assert claim.id is not None
    assert claim.submission_id == submission.id
    assert claim.text == "Test claim"
    assert claim.status == ClaimStatus.draft
    assert claim.created_at.tzinfo == timezone.utc


def test_claim_status_persistence(db_session):
    submission = Submission(input_type=InputType.text, input_text="Test")
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    claim = Claim(submission_id=submission.id, text="Test claim")
    db_session.add(claim)
    db_session.commit()
    db_session.refresh(claim)

    # Verify that enum status values persist in the database
    claim.status = ClaimStatus.approved
    db_session.commit()
    assert claim.status == ClaimStatus.approved

    claim.status = ClaimStatus.queued
    db_session.commit()
    assert claim.status == ClaimStatus.queued

    claim.status = ClaimStatus.excluded
    db_session.commit()
    assert claim.status == ClaimStatus.excluded


def test_verdict_creation_and_contradiction_flag(db_session):
    submission = Submission(input_type=InputType.text, input_text="Test")
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    claim = Claim(submission_id=submission.id, text="Test claim", status=ClaimStatus.done)
    db_session.add(claim)
    db_session.commit()
    db_session.refresh(claim)

    verdict = Verdict(
        claim_id=claim.id,
        label=VerdictLabel.supported,
        explanation="Supported by evidence",
        contradiction_flag=False,
    )
    db_session.add(verdict)
    db_session.commit()
    db_session.refresh(verdict)

    assert verdict.id is not None
    assert verdict.claim_id == claim.id
    assert verdict.label == VerdictLabel.supported
    assert verdict.contradiction_flag is False
    assert verdict.created_at.tzinfo == timezone.utc

    # Test contradiction flag true
    verdict2 = Verdict(
        claim_id=claim.id,
        label=VerdictLabel.refuted,
        explanation="Refuted by evidence",
        contradiction_flag=True,
        contradiction_reason="Conflicting sources",
    )
    db_session.add(verdict2)
    db_session.commit()
    db_session.refresh(verdict2)
    assert verdict2.contradiction_flag is True
    assert verdict2.contradiction_reason == "Conflicting sources"


def test_evidence_creation(db_session):
    submission = Submission(input_type=InputType.text, input_text="Test")
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    claim = Claim(submission_id=submission.id, text="Test claim", status=ClaimStatus.done)
    db_session.add(claim)
    db_session.commit()
    db_session.refresh(claim)

    verdict = Verdict(
        claim_id=claim.id,
        label=VerdictLabel.supported,
        explanation="Supported",
        contradiction_flag=False,
    )
    db_session.add(verdict)
    db_session.commit()
    db_session.refresh(verdict)

    evidence = Evidence(
        verdict_id=verdict.id,
        source_type=SourceType.document,
        content_type=ContentType.full_text,
        classification=EvidenceClassification.supports,
        title="Test Document",
        source_ref="page 5",
        snippet="Relevant text snippet",
        relevance_score=0.95,
    )
    db_session.add(evidence)
    db_session.commit()
    db_session.refresh(evidence)

    assert evidence.id is not None
    assert evidence.verdict_id == verdict.id
    assert evidence.source_type == SourceType.document
    assert evidence.classification == EvidenceClassification.supports
    assert evidence.relevance_score == 0.95
    assert evidence.retrieved_at.tzinfo == timezone.utc


def test_eval_score_float_precision(db_session):
    submission = Submission(input_type=InputType.text, input_text="Test")
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    claim = Claim(submission_id=submission.id, text="Test claim", status=ClaimStatus.done)
    db_session.add(claim)
    db_session.commit()
    db_session.refresh(claim)

    verdict = Verdict(
        claim_id=claim.id,
        label=VerdictLabel.supported,
        explanation="Supported",
        contradiction_flag=False,
    )
    db_session.add(verdict)
    db_session.commit()
    db_session.refresh(verdict)

    eval_score = EvalScore(
        verdict_id=verdict.id,
        faithfulness=0.875,
        context_precision=0.92,
        judge_model="gpt-4",
    )
    db_session.add(eval_score)
    db_session.commit()
    db_session.refresh(eval_score)

    assert eval_score.faithfulness == 0.875
    assert eval_score.context_precision == 0.92
    assert eval_score.judge_model == "gpt-4"
    assert eval_score.created_at.tzinfo == timezone.utc


def test_feedback_creation(db_session):
    submission = Submission(input_type=InputType.text, input_text="Test")
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    claim = Claim(submission_id=submission.id, text="Test claim", status=ClaimStatus.done)
    db_session.add(claim)
    db_session.commit()
    db_session.refresh(claim)

    verdict = Verdict(
        claim_id=claim.id,
        label=VerdictLabel.supported,
        explanation="Supported",
        contradiction_flag=False,
    )
    db_session.add(verdict)
    db_session.commit()
    db_session.refresh(verdict)

    feedback = Feedback(
        verdict_id=verdict.id,
        rating=5,
        comment="Accurate verdict",
    )
    db_session.add(feedback)
    db_session.commit()
    db_session.refresh(feedback)

    assert feedback.rating == 5
    assert feedback.comment == "Accurate verdict"
    assert feedback.created_at.tzinfo == timezone.utc


def test_pending_action_jsonb_payload(db_session):
    action = PendingAction(
        tool_name="add_document",
        payload={"filename": "test.pdf", "content": "base64..."},
        requested_by="user123",
    )
    db_session.add(action)
    db_session.commit()
    db_session.refresh(action)

    assert action.id is not None
    assert action.tool_name == "add_document"
    assert action.payload == {"filename": "test.pdf", "content": "base64..."}
    assert action.status == PendingActionStatus.pending
    assert action.requested_by == "user123"
    assert action.created_at.tzinfo == timezone.utc


def test_relationships_submission_claims(db_session):
    submission = Submission(input_type=InputType.text, input_text="Test")
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    claim1 = Claim(submission_id=submission.id, text="Claim 1")
    claim2 = Claim(submission_id=submission.id, text="Claim 2")
    db_session.add_all([claim1, claim2])
    db_session.commit()

    db_session.refresh(submission)
    assert len(submission.claims) == 2
    assert submission.claims[0].text in ["Claim 1", "Claim 2"]


def test_relationships_claim_verdicts(db_session):
    submission = Submission(input_type=InputType.text, input_text="Test")
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    claim = Claim(submission_id=submission.id, text="Test claim", status=ClaimStatus.done)
    db_session.add(claim)
    db_session.commit()
    db_session.refresh(claim)

    verdict1 = Verdict(claim_id=claim.id, label=VerdictLabel.supported, explanation="E1", contradiction_flag=False)
    verdict2 = Verdict(claim_id=claim.id, label=VerdictLabel.refuted, explanation="E2", contradiction_flag=True)
    db_session.add_all([verdict1, verdict2])
    db_session.commit()

    db_session.refresh(claim)
    assert len(claim.verdicts) == 2


def test_relationships_verdict_evidence(db_session):
    submission = Submission(input_type=InputType.text, input_text="Test")
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    claim = Claim(submission_id=submission.id, text="Test claim", status=ClaimStatus.done)
    db_session.add(claim)
    db_session.commit()
    db_session.refresh(claim)

    verdict = Verdict(claim_id=claim.id, label=VerdictLabel.supported, explanation="E", contradiction_flag=False)
    db_session.add(verdict)
    db_session.commit()
    db_session.refresh(verdict)

    e1 = Evidence(verdict_id=verdict.id, source_type=SourceType.document, content_type=ContentType.full_text,
                  classification=EvidenceClassification.supports, snippet="S1")
    e2 = Evidence(verdict_id=verdict.id, source_type=SourceType.web, content_type=ContentType.full_text,
                  classification=EvidenceClassification.refutes, snippet="S2")
    db_session.add_all([e1, e2])
    db_session.commit()

    db_session.refresh(verdict)
    assert len(verdict.evidence) == 2


def test_cascade_delete_submission_claims(db_session):
    submission = Submission(input_type=InputType.text, input_text="Test")
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    claim = Claim(submission_id=submission.id, text="Test claim")
    db_session.add(claim)
    db_session.commit()

    db_session.delete(submission)
    db_session.commit()

    remaining = db_session.query(Claim).filter_by(submission_id=submission.id).all()
    assert len(remaining) == 0


def test_cascade_delete_verdict_evidence(db_session):
    submission = Submission(input_type=InputType.text, input_text="Test")
    db_session.add(submission)
    db_session.commit()
    db_session.refresh(submission)

    claim = Claim(submission_id=submission.id, text="Test claim", status=ClaimStatus.done)
    db_session.add(claim)
    db_session.commit()
    db_session.refresh(claim)

    verdict = Verdict(claim_id=claim.id, label=VerdictLabel.supported, explanation="E", contradiction_flag=False)
    db_session.add(verdict)
    db_session.commit()
    db_session.refresh(verdict)

    evidence = Evidence(verdict_id=verdict.id, source_type=SourceType.document, content_type=ContentType.full_text,
                        classification=EvidenceClassification.supports, snippet="S")
    db_session.add(evidence)
    db_session.commit()

    db_session.delete(verdict)
    db_session.commit()

    remaining = db_session.query(Evidence).filter_by(verdict_id=verdict.id).all()
    assert len(remaining) == 0


def test_indexes_exist(db_session):
    """Verify that indexes are created on FK columns."""
    from sqlalchemy import inspect
    inspector = inspect(db_session.bind)

    # Check claims table has index on submission_id
    claim_indexes = [ix["name"] for ix in inspector.get_indexes("claims")]
    assert any("submission_id" in name for name in claim_indexes)

    # Check verdicts table has index on claim_id
    verdict_indexes = [ix["name"] for ix in inspector.get_indexes("verdicts")]
    assert any("claim_id" in name for name in verdict_indexes)

    # Check evidence table has index on verdict_id
    evidence_indexes = [ix["name"] for ix in inspector.get_indexes("evidence")]
    assert any("verdict_id" in name for name in evidence_indexes)


def test_foreign_key_rejection_claim_submission(db_session):
    """Test that adding a claim with a non-existent submission_id raises IntegrityError."""
    from uuid import uuid4

    claim = Claim(
        submission_id=uuid4(),
        text="Orphan claim",
        status=ClaimStatus.draft,
    )

    try:
        db_session.add(claim)
        with pytest.raises(IntegrityError):
            db_session.flush()
    finally:
        db_session.rollback()


def test_foreign_key_rejection_submission_document(db_session):
    """Reject submissions referencing nonexistent documents."""

    submission = Submission(
        input_type=InputType.pdf,
        document_id=uuid.uuid4(),
        status=SubmissionStatus.queued,
    )

    try:
        db_session.add(submission)

        with pytest.raises(IntegrityError) as error:
            db_session.flush()

        assert error.value.orig.sqlstate == "23503"

    finally:
        db_session.rollback()


def test_foreign_key_rejection_evidence_nonexistent_verdict(db_session):
    """Test that adding evidence with a non-existent verdict_id raises IntegrityError."""
    from uuid import uuid4

    evidence = Evidence(
        verdict_id=uuid4(),
        source_type="document",
        content_type="full_text",
        classification="supports",
        snippet="Relevant text",
    )

    try:
        db_session.add(evidence)
        with pytest.raises(IntegrityError):
            db_session.flush()
    finally:
        db_session.rollback()
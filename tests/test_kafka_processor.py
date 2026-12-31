from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from common.models import (
    Claim,
    ClaimStatus,
    InputType,
    KafkaOutboxEvent,
    KafkaProcessedEvent,
    Submission,
    SubmissionStatus,
    Verdict,
)
import services.kafka_worker.processor as processor


def make_session_factory(test_engine):
    return sessionmaker(
        bind=test_engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )


def seed_submission(factory, claim_count=1):
    submission_id = uuid4()
    claim_ids = [uuid4() for _ in range(claim_count)]

    with factory.begin() as db:
        db.add(
            Submission(
                id=submission_id,
                input_type=InputType.text,
                input_text="Test submission",
                status=SubmissionStatus.verifying,
                selected_sources=[],
            )
        )
        for index, claim_id in enumerate(claim_ids):
            db.add(
                Claim(
                    id=claim_id,
                    submission_id=submission_id,
                    text=f"Test claim {index + 1}",
                    status=ClaimStatus.approved,
                )
            )

    return submission_id, claim_ids


def cleanup(factory, submission_id, claim_ids, event_ids):
    with factory.begin() as db:
        db.query(KafkaOutboxEvent).filter(
            KafkaOutboxEvent.aggregate_id.in_(claim_ids)
        ).delete(synchronize_session=False)

        for event_id in event_ids:
            event = db.get(KafkaProcessedEvent, event_id)
            if event:
                db.delete(event)

        submission = db.get(Submission, submission_id)
        if submission:
            db.delete(submission)


def fake_graph_result(*args, **kwargs):
    return {
        "verdict": "supported",
        "explanation": "Test verification result.",
        "confidence": 0.95,
        "evidence": [],
    }


def test_successful_claim_completes_submission(test_engine, monkeypatch):
    factory = make_session_factory(test_engine)
    submission_id, claim_ids = seed_submission(factory)
    event_id = uuid4()

    monkeypatch.setattr(processor, "SessionLocal", factory)
    monkeypatch.setattr(
        processor.agent_graph, "invoke", fake_graph_result
    )

    try:
        result = processor.process_claim_event(
            {
                "event_id": str(event_id),
                "claim_id": str(claim_ids[0]),
                "submission_id": str(submission_id),
            },
            topic="claim.submitted",
            partition=0,
            offset=1,
        )

        assert result is True

        with factory() as db:
            claim = db.get(Claim, claim_ids[0])
            submission = db.get(Submission, submission_id)
            verdicts = db.scalars(
                select(Verdict).where(
                    Verdict.claim_id == claim_ids[0]
                )
            ).all()

            assert claim.status == ClaimStatus.done
            assert submission.status == SubmissionStatus.completed
            assert len(verdicts) == 1
            assert db.get(KafkaProcessedEvent, event_id) is not None

    finally:
        cleanup(factory, submission_id, claim_ids, [event_id])


def test_failed_then_successful_claim_marks_submission_partial(
    test_engine, monkeypatch
):
    factory = make_session_factory(test_engine)
    submission_id, claim_ids = seed_submission(factory, claim_count=2)
    failed_event_id = uuid4()
    success_event_id = uuid4()

    monkeypatch.setattr(processor, "SessionLocal", factory)
    monkeypatch.setattr(
        processor.agent_graph, "invoke", fake_graph_result
    )

    try:
        processor.mark_claim_failed(
            {"claim_id": str(claim_ids[0])}
        )

        with factory() as db:
            assert (
                db.get(Submission, submission_id).status
                == SubmissionStatus.verifying
            )

        processor.process_claim_event(
            {
                "event_id": str(success_event_id),
                "claim_id": str(claim_ids[1]),
                "submission_id": str(submission_id),
            },
            topic="claim.submitted",
            partition=0,
            offset=2,
        )

        with factory() as db:
            assert (
                db.get(Claim, claim_ids[0]).status
                == ClaimStatus.failed
            )
            assert (
                db.get(Claim, claim_ids[1]).status
                == ClaimStatus.done
            )
            assert (
                db.get(Submission, submission_id).status
                == SubmissionStatus.partial
            )

    finally:
        cleanup(
            factory,
            submission_id,
            claim_ids,
            [failed_event_id, success_event_id],
        )


def test_all_claims_failed_marks_submission_failed(
    test_engine, monkeypatch
):
    factory = make_session_factory(test_engine)
    submission_id, claim_ids = seed_submission(factory)
    monkeypatch.setattr(processor, "SessionLocal", factory)

    try:
        processor.mark_claim_failed(
            {"claim_id": str(claim_ids[0])}
        )

        with factory() as db:
            assert (
                db.get(Claim, claim_ids[0]).status
                == ClaimStatus.failed
            )
            assert (
                db.get(Submission, submission_id).status
                == SubmissionStatus.failed
            )

    finally:
        cleanup(factory, submission_id, claim_ids, [])


def test_duplicate_event_does_not_create_second_verdict(
    test_engine, monkeypatch
):
    factory = make_session_factory(test_engine)
    submission_id, claim_ids = seed_submission(factory)
    event_id = uuid4()
    graph_calls = []

    def tracked_graph(*args, **kwargs):
        graph_calls.append(1)
        return fake_graph_result()

    monkeypatch.setattr(processor, "SessionLocal", factory)
    monkeypatch.setattr(
        processor.agent_graph, "invoke", tracked_graph
    )

    payload = {
        "event_id": str(event_id),
        "claim_id": str(claim_ids[0]),
        "submission_id": str(submission_id),
    }

    try:
        first = processor.process_claim_event(
            payload, "claim.submitted", 0, 3
        )
        second = processor.process_claim_event(
            payload, "claim.submitted", 0, 3
        )

        assert first is True
        assert second is False
        assert len(graph_calls) == 1

        with factory() as db:
            verdicts = db.scalars(
                select(Verdict).where(
                    Verdict.claim_id == claim_ids[0]
                )
            ).all()
            assert len(verdicts) == 1

    finally:
        cleanup(factory, submission_id, claim_ids, [event_id])

def test_academic_evidence_is_persisted(test_engine, monkeypatch):
    factory = make_session_factory(test_engine)
    submission_id, claim_ids = seed_submission(factory)
    event_id = uuid4()

    academic_evidence = {
        "source": "academic",
        "title": "Research on Retrieval-Augmented Generation",
        "url": "https://openalex.org/W123456",
        "doi": "https://doi.org/10.1234/example",
        "year": 2025,
        "cited_by_count": 42,
        "text": "This is the research abstract.",
    }

    captured_state = {}

    def academic_graph(state):
        captured_state.update(state)
        return {
            "verdict": "supported",
            "explanation": "Supported by academic evidence.",
            "confidence": 0.95,
            "evidence": [academic_evidence],
        }

    monkeypatch.setattr(processor, "SessionLocal", factory)
    monkeypatch.setattr(
        processor.agent_graph, "invoke", academic_graph
    )

    try:
        result = processor.process_claim_event(
            {
                "event_id": str(event_id),
                "claim_id": str(claim_ids[0]),
                "submission_id": str(submission_id),
            },
            topic="claim.submitted",
            partition=0,
            offset=4,
        )

        assert result is True
        assert captured_state["selected_sources"] == []

        with factory() as db:
            verdict = db.scalar(
                select(Verdict).where(
                    Verdict.claim_id == claim_ids[0]
                )
            )
            assert verdict is not None

            evidence = db.scalar(
                select(processor.Evidence).where(
                    processor.Evidence.verdict_id == verdict.id
                )
            )

            assert evidence is not None
            assert evidence.source_type.value == "academic"
            assert evidence.content_type.value == "abstract"
            assert evidence.title == academic_evidence["title"]
            assert evidence.source_url == academic_evidence["url"]
            assert evidence.source_ref == academic_evidence["doi"]
            assert evidence.snippet == academic_evidence["text"]
            assert evidence.citation_count == 42

    finally:
        cleanup(factory, submission_id, claim_ids, [event_id])
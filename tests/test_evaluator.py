from uuid import uuid4
from unittest.mock import AsyncMock, Mock

import pytest

from common.models import (
    Claim,
    ClaimStatus,
    ContentType,
    Evidence,
    EvidenceClassification,
    EvalScore,
    InputType,
    SourceType,
    Submission,
    SubmissionStatus,
    Verdict,
    VerdictLabel,
)
import services.eval_worker.evaluator as evaluator


def seed_verdict(factory, with_evidence=True):
    submission_id = uuid4()
    claim_id = uuid4()
    verdict_id = uuid4()

    with factory.begin() as db:
        db.add(Submission(
            id=submission_id,
            input_type=InputType.text,
            input_text="Test submission",
            status=SubmissionStatus.verifying,
            selected_sources=[],
        ))
        db.add(Claim(
            id=claim_id,
            submission_id=submission_id,
            text="The university was established in 2017.",
            status=ClaimStatus.done,
        ))
        db.add(Verdict(
            id=verdict_id,
            claim_id=claim_id,
            label=VerdictLabel.supported,
            explanation="The evidence confirms establishment in 2017.",
        ))
        if with_evidence:
            db.add(Evidence(
                verdict_id=verdict_id,
                source_type=SourceType.document,
                content_type=ContentType.full_text,
                classification=EvidenceClassification.supports,
                snippet="The university was established in 2017.",
            ))

    return submission_id, verdict_id


def cleanup(factory, submission_id, verdict_id):
    with factory.begin() as db:
        db.query(EvalScore).filter(
            EvalScore.verdict_id == verdict_id
        ).delete(synchronize_session=False)
        verdict = db.get(Verdict, verdict_id)
        if verdict:
            db.delete(verdict)
        submission = db.get(Submission, submission_id)
        if submission:
            db.delete(submission)


def fake_metrics():
    faithfulness = Mock()
    faithfulness.ascore = AsyncMock(
        return_value=Mock(value=0.9)
    )
    precision = Mock()
    precision.ascore = AsyncMock(
        return_value=Mock(value=0.8)
    )
    return faithfulness, precision


def test_evaluate_verdict_persists_scores(test_engine, monkeypatch):
    from tests.test_kafka_processor import make_session_factory

    factory = make_session_factory(test_engine)
    submission_id, verdict_id = seed_verdict(factory)
    faithfulness, precision = fake_metrics()

    monkeypatch.setattr(
        evaluator,
        "_build_metrics",
        lambda: (faithfulness, precision, "test-judge"),
    )

    try:
        assert evaluator.evaluate_verdict(
            str(verdict_id), session_factory=factory
        ) is True

        with factory() as db:
            score = db.query(EvalScore).filter_by(
                verdict_id=verdict_id
            ).one()
            assert score.faithfulness == 0.9
            assert score.context_precision == 0.8
            assert score.judge_model == "test-judge"

        faithfulness.ascore.assert_awaited_once()
        precision.ascore.assert_awaited_once()
    finally:
        cleanup(factory, submission_id, verdict_id)


def test_duplicate_evaluation_is_idempotent(test_engine, monkeypatch):
    from tests.test_kafka_processor import make_session_factory

    factory = make_session_factory(test_engine)
    submission_id, verdict_id = seed_verdict(factory)
    faithfulness, precision = fake_metrics()

    monkeypatch.setattr(
        evaluator,
        "_build_metrics",
        lambda: (faithfulness, precision, "test-judge"),
    )

    try:
        assert evaluator.evaluate_verdict(
            str(verdict_id), session_factory=factory
        ) is True
        assert evaluator.evaluate_verdict(
            str(verdict_id), session_factory=factory
        ) is False

        with factory() as db:
            count = db.query(EvalScore).filter_by(
                verdict_id=verdict_id
            ).count()
            assert count == 1

        faithfulness.ascore.assert_awaited_once()
        precision.ascore.assert_awaited_once()
    finally:
        cleanup(factory, submission_id, verdict_id)


def test_no_evidence_persists_null_scores(test_engine, monkeypatch):
    from tests.test_kafka_processor import make_session_factory

    factory = make_session_factory(test_engine)
    submission_id, verdict_id = seed_verdict(
        factory, with_evidence=False
    )

    monkeypatch.setattr(
        evaluator,
        "_build_metrics",
        Mock(side_effect=AssertionError("Metrics must not run")),
    )

    try:
        assert evaluator.evaluate_verdict(
            str(verdict_id), session_factory=factory
        ) is True

        with factory() as db:
            score = db.query(EvalScore).filter_by(
                verdict_id=verdict_id
            ).one()
            assert score.faithfulness is None
            assert score.context_precision is None
            assert score.judge_model
    finally:
        cleanup(factory, submission_id, verdict_id)

def test_evaluator_passes_labelled_evidence_contexts(test_engine, monkeypatch):
    from tests.test_kafka_processor import make_session_factory

    factory = make_session_factory(test_engine)
    submission_id, verdict_id = seed_verdict(factory)
    captured = {}

    async def capture_score(claim, explanation, contexts, faithfulness, precision):
        captured["contexts"] = contexts
        return 0.9, 0.8

    monkeypatch.setattr(
        evaluator,
        "_score",
        capture_score,
    )
    monkeypatch.setattr(
        evaluator,
        "_build_metrics",
        lambda: (Mock(), Mock(), "test-judge"),
    )

    try:
        assert evaluator.evaluate_verdict(
            str(verdict_id), session_factory=factory
        ) is True

        assert len(captured["contexts"]) == 1
        assert captured["contexts"][0].startswith("Evidence 1 |")
        assert "The university was established in 2017." in captured["contexts"][0]
    finally:
        cleanup(factory, submission_id, verdict_id)

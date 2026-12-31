import logging
from uuid import UUID, uuid4

from sqlalchemy import select

from common.database import SessionLocal
from common.models import (
    Claim,
    ClaimStatus,
    ContentType,
    Evidence,
    EvidenceClassification,
    KafkaOutboxEvent,
    OutboxEvent,
    KafkaProcessedEvent,
    SourceType,
    Submission,
    SubmissionStatus,
    Verdict,
    VerdictLabel,
)
from services.agent_service.graph import agent_graph

logger = logging.getLogger(__name__)


def process_claim_event(
    payload: dict,
    topic: str,
    partition: int,
    offset: int,
) -> bool:
    """Verify one approved claim and persist the result exactly once."""

    if not isinstance(payload, dict):
        raise ValueError("Kafka event payload must be a JSON object.")

    try:
        event_id = UUID(payload["event_id"])
        claim_id = UUID(payload["claim_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("Kafka event has invalid event_id or claim_id.") from exc

    if topic != "claim.submitted":
        raise ValueError(f"Unsupported Kafka topic: {topic}")

    # Fast duplicate check before running the potentially expensive graph.
    with SessionLocal() as db:
        if db.get(KafkaProcessedEvent, event_id) is not None:
            logger.info("Event %s was already processed.", event_id)
            return False

        claim = db.get(Claim, claim_id)
        if claim is None:
            raise ValueError(f"Claim {claim_id} does not exist.")

        if claim.status not in (ClaimStatus.approved, ClaimStatus.queued):
            raise ValueError(
                f"Claim {claim_id} is not eligible for verification: "
                f"{claim.status.value}"
            )

        submission = db.get(Submission, claim.submission_id)
        if submission is None:
            raise ValueError(f"Submission for claim {claim_id} was not found.")

        submission_id = submission.id
        claim_text = claim.text
        document_id = str(submission.document_id) if submission.document_id else None
        selected_sources = submission.selected_sources

    if payload.get("submission_id") and UUID(payload["submission_id"]) != submission_id:
        raise ValueError("Kafka event submission_id does not match the claim.")

    # Run the existing verification graph outside the database transaction.
    result = agent_graph.invoke(
        {
            "claim": claim_text,
            "document_id": document_id,
            "selected_sources": selected_sources,
            "limit": 5,
        }
    )

    label = VerdictLabel(result["verdict"])
    explanation = result["explanation"]
    confidence = result.get("confidence")
    evidence_items = result.get("evidence", [])

    verdict_id = uuid4()
    verdict_event_id = uuid4()

    with SessionLocal() as db:
        try:
            # Recheck inbox inside the persistence transaction.
            if db.get(KafkaProcessedEvent, event_id) is not None:
                return False

            # Serialize completion updates for this submission.
            locked_submission = db.scalar(
                select(Submission)
                .where(Submission.id == submission_id)
                .with_for_update()
            )

            if locked_submission is None:
                raise ValueError("Submission no longer exists.")

            locked_claim = db.scalar(
                select(Claim)
                .where(Claim.id == claim_id)
                .with_for_update()
            )

            if locked_claim is None:
                raise ValueError(f"Claim {claim_id} no longer exists.")

            # Another delivery may have completed this claim already.
            if locked_claim.status == ClaimStatus.done:
                db.add(
                    KafkaProcessedEvent(
                        event_id=event_id,
                        topic=topic,
                        partition=partition,
                        offset=offset,
                    )
                )
                db.commit()
                return False

            verdict = Verdict(
                id=verdict_id,
                claim_id=claim_id,
                label=label,
                explanation=explanation,
                confidence=confidence,
            )
            db.add(verdict)
            db.flush()

            for item in evidence_items:
                source = item.get("source")
                content_type = ContentType.full_text
                citation_count = None

                if source == "web":
                    source_type = SourceType.web
                    source_ref = None
                    title = item.get("title")
                    source_url = item.get("url")

                elif source == "academic":
                    source_type = SourceType.academic
                    content_type = ContentType.abstract
                    source_ref = item.get("doi")
                    title = item.get("title")
                    source_url = item.get("url")
                    citation_count = item.get("cited_by_count")

                elif all(
                    key in item
                    for key in ("document_id", "page", "chunk_index")
                ):
                    source_type = SourceType.document
                    source_ref = (
                        f'{item["document_id"]}:'
                        f'{item["page"]}:'
                        f'{item["chunk_index"]}'
                    )
                    title = None
                    source_url = None

                else:
                    raise ValueError(
                        "Evidence has an unsupported or incomplete source."
                    )

                snippet = item.get("text")
                if not isinstance(snippet, str) or not snippet.strip():
                    raise ValueError("Evidence is missing its text snippet.")

                score = item.get("rerank_score", item.get("score"))
                if score is not None:
                    score = float(score)

                db.add(
                    Evidence(
                        verdict_id=verdict_id,
                        source_type=source_type,
                        content_type=content_type,
                        classification=EvidenceClassification.unclassified,
                        title=title,
                        source_url=source_url,
                        source_ref=source_ref,
                        snippet=snippet,
                        citation_count=citation_count,
                        relevance_score=score,
                    )
                )

            locked_claim.status = ClaimStatus.done
            db.flush()

            statuses = db.scalars(
                select(Claim.status)
                .where(Claim.submission_id == submission_id)
            ).all()

            active = (
                ClaimStatus.approved,
                ClaimStatus.queued,
                ClaimStatus.running,
            )

            if not any(st in active for st in statuses):
                if ClaimStatus.failed in statuses:
                    locked_submission.status = SubmissionStatus.partial
                else:
                    locked_submission.status = SubmissionStatus.completed

            db.add(
                KafkaOutboxEvent(
                    id=verdict_event_id,
                    topic="verdict.issued",
                    event_key=str(claim_id),
                    event_type="verdict.issued",
                    aggregate_type="claim",
                    aggregate_id=claim_id,
                    payload={
                        "event_id": str(verdict_event_id),
                        "claim_id": str(claim_id),
                        "verdict_id": str(verdict_id),
                        "label": label.value,
                        "explanation": explanation,
                        "confidence": confidence,
                    },
                )
            )

            db.add(
                OutboxEvent(
                    event_type="verdict.evaluation.requested",
                    aggregate_type="verdict",
                    aggregate_id=verdict_id,
                    payload={"verdict_id": str(verdict_id)},
                )
            )

            db.add(
                KafkaProcessedEvent(
                    event_id=event_id,
                    topic=topic,
                    partition=partition,
                    offset=offset,
                )
            )

            db.commit()

        except Exception:
            db.rollback()
            raise

    logger.info(
        "Claim %s verified. Verdict=%s, evidence_count=%s",
        claim_id,
        label.value,
        len(evidence_items),
    )
    return True


def mark_claim_failed(payload: dict) -> None:
    """Record terminal failure after the DLQ acknowledges the event."""

    try:
        claim_id = UUID(payload["claim_id"])
    except (KeyError, TypeError, ValueError):
        logger.warning("Cannot mark failure: invalid claim ID.")
        return

    with SessionLocal() as db:
        claim = db.get(Claim, claim_id)
        if claim is None:
            return

        submission_id = claim.submission_id

        submission = db.scalar(
            select(Submission)
            .where(Submission.id == submission_id)
            .with_for_update()
        )

        if submission is None:
            return

        claim = db.scalar(
            select(Claim)
            .where(Claim.id == claim_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

        if claim is None or claim.status not in (
            ClaimStatus.approved,
            ClaimStatus.queued,
            ClaimStatus.running,
            ClaimStatus.failed,
        ):
            return

        claim.status = ClaimStatus.failed
        db.flush()

        statuses = db.scalars(
            select(Claim.status)
            .where(Claim.submission_id == submission_id)
        ).all()

        active = (
            ClaimStatus.approved,
            ClaimStatus.queued,
            ClaimStatus.running,
        )

        if not any(st in active for st in statuses):
            if ClaimStatus.done in statuses:
                submission.status = SubmissionStatus.partial
            else:
                submission.status = SubmissionStatus.failed

        db.commit()

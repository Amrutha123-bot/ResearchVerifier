from datetime import timedelta
from uuid import uuid4

from sqlalchemy import or_, select

from common.database import SessionLocal
from common.models import OutboxEvent, utc_now
from common.mq import (
    publish_ingestion_job,
    publish_evaluation_job,
)


def dispatch_one(session_factory=SessionLocal, event_id=None):
    owner = str(uuid4())
    now = utc_now()

    with session_factory.begin() as db:
        query = (
            select(OutboxEvent)
            .where(
                OutboxEvent.status == "pending",
                or_(
                    OutboxEvent.locked_until.is_(None),
                    OutboxEvent.locked_until <= now,
                ),
            )
            .order_by(OutboxEvent.created_at)
        )

        if event_id is not None:
            query = query.where(OutboxEvent.id == event_id)

        event = db.scalar(
            query.with_for_update(skip_locked=True).limit(1)
        )

        if event is None:
            return False

        event_id = event.id
        event_type = event.event_type
        payload = dict(event.payload)
        event.locked_by = owner
        event.locked_until = now + timedelta(seconds=60)
        event.attempts += 1

    try:
        if event_type == "document.ingestion.requested":
            publish_ingestion_job(
                payload["document_id"],
                payload["file_path"],
            )
        elif event_type == "verdict.evaluation.requested":
            publish_evaluation_job(payload["verdict_id"])
        else:
            raise ValueError(
                f"Unsupported outbox event type: {event_type}"
            )

    except Exception as exc:
        with session_factory.begin() as db:
            event = db.scalar(
                select(OutboxEvent)
                .where(
                    OutboxEvent.id == event_id,
                    OutboxEvent.locked_by == owner,
                )
                .with_for_update()
            )
            if event:
                event.last_error = type(exc).__name__
                event.locked_by = None
                event.locked_until = utc_now() + timedelta(seconds=10)

        return True

    with session_factory.begin() as db:
        event = db.scalar(
            select(OutboxEvent)
            .where(
                OutboxEvent.id == event_id,
                OutboxEvent.locked_by == owner,
            )
            .with_for_update()
        )
        if event:
            event.status = "published"
            event.published_at = utc_now()
            event.last_error = None
            event.locked_by = None
            event.locked_until = None

    return True

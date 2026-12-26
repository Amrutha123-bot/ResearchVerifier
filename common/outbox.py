from datetime import timedelta
from uuid import uuid4

from sqlalchemy import or_, select

from common.database import SessionLocal
from common.models import OutboxEvent, utc_now
from common.mq import publish_ingestion_job


def dispatch_one(session_factory=SessionLocal):
    owner = str(uuid4())
    now = utc_now()

    with session_factory.begin() as db:
        event = db.scalar(
            select(OutboxEvent)
            .where(
                OutboxEvent.status == "pending",
                or_(
                    OutboxEvent.locked_until.is_(None),
                    OutboxEvent.locked_until <= now,
                ),
            )
            .order_by(OutboxEvent.created_at)
            .with_for_update(skip_locked=True)
            .limit(1)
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
        if event_type != "document.ingestion.requested":
            raise ValueError("Unsupported outbox event type")

        publish_ingestion_job(
            payload["document_id"],
            payload["file_path"],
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


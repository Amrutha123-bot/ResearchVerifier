from datetime import timedelta
from uuid import uuid4

from sqlalchemy import or_, select

from common.database import SessionLocal
from common.kafka import publish_kafka_event
from common.models import KafkaOutboxEvent, utc_now


SUPPORTED_TOPICS = {
    "claim.submitted",
    "verdict.issued",
    "feedback.given",
}


def dispatch_one(session_factory=SessionLocal):
    owner = str(uuid4())
    now = utc_now()

    with session_factory.begin() as db:
        event = db.scalar(
            select(KafkaOutboxEvent)
            .where(
                KafkaOutboxEvent.status == "pending",
                or_(
                    KafkaOutboxEvent.locked_until.is_(None),
                    KafkaOutboxEvent.locked_until <= now,
                ),
            )
            .order_by(KafkaOutboxEvent.created_at)
            .with_for_update(skip_locked=True)
            .limit(1)
        )

        if event is None:
            return False

        event_id = event.id
        topic = event.topic
        event_key = event.event_key
        payload = dict(event.payload)

        event.locked_by = owner
        event.locked_until = now + timedelta(seconds=60)
        event.attempts += 1

    try:
        if topic not in SUPPORTED_TOPICS:
            raise ValueError(f"Unsupported Kafka topic: {topic}")

        publish_kafka_event(
            topic=topic,
            event_key=event_key,
            payload=payload,
        )

    except Exception as exc:
        with session_factory.begin() as db:
            event = db.scalar(
                select(KafkaOutboxEvent)
                .where(
                    KafkaOutboxEvent.id == event_id,
                    KafkaOutboxEvent.locked_by == owner,
                )
                .with_for_update()
            )

            if event:
                event.last_error = (
                    f"{type(exc).__name__}: {exc}"
                )[:2000]
                event.locked_by = None
                event.locked_until = (
                    utc_now() + timedelta(seconds=10)
                )

        return True

    with session_factory.begin() as db:
        event = db.scalar(
            select(KafkaOutboxEvent)
            .where(
                KafkaOutboxEvent.id == event_id,
                KafkaOutboxEvent.locked_by == owner,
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

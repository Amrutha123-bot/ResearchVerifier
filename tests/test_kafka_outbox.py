from datetime import datetime, timezone
from sqlalchemy.orm import sessionmaker

from common.models import KafkaOutboxEvent
import common.kafka_outbox as kafka_outbox


def test_dispatch_one_publishes_pending_event(test_engine, monkeypatch):
    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )

    published = []
    monkeypatch.setattr(
        kafka_outbox,
        "publish_kafka_event",
        lambda **kwargs: published.append(kwargs),
    )

    event_id = None

    try:
        with TestSessionLocal.begin() as db:
            event = KafkaOutboxEvent(
                topic="claim.submitted",
                event_key="claim-123",
                event_type="claim.submitted",
                aggregate_type="claim",
                aggregate_id=__import__("uuid").uuid4(),
                payload={"event_id": "event-123", "data": {"claim_id": "claim-123"}},
            )
            db.add(event)
            db.flush()
            event_id = event.id

        assert kafka_outbox.dispatch_one(TestSessionLocal) is True
        assert published == [{
            "topic": "claim.submitted",
            "event_key": "claim-123",
            "payload": {
                "event_id": "event-123",
                "data": {"claim_id": "claim-123"},
            },
        }]

        with TestSessionLocal() as db:
            saved = db.get(KafkaOutboxEvent, event_id)
            assert saved.status == "published"
            assert saved.published_at is not None
            assert saved.attempts == 1
            assert saved.locked_by is None
            assert saved.locked_until is None
            assert saved.last_error is None

    finally:
        with TestSessionLocal.begin() as db:
            if event_id is not None:
                db.query(KafkaOutboxEvent).filter(
                    KafkaOutboxEvent.id == event_id
                ).delete(synchronize_session=False)


def test_dispatch_one_schedules_retry_after_publish_failure(
    test_engine, monkeypatch
):
    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )

    def fail_publish(**kwargs):
        raise RuntimeError("broker unavailable")

    monkeypatch.setattr(
        kafka_outbox,
        "publish_kafka_event",
        fail_publish,
    )

    event_id = None

    try:
        with TestSessionLocal.begin() as db:
            event = KafkaOutboxEvent(
                topic="verdict.issued",
                event_key="claim-456",
                event_type="verdict.issued",
                aggregate_type="claim",
                aggregate_id=__import__("uuid").uuid4(),
                payload={"event_id": "event-456"},
            )
            db.add(event)
            db.flush()
            event_id = event.id

        assert kafka_outbox.dispatch_one(TestSessionLocal) is True

        with TestSessionLocal() as db:
            saved = db.get(KafkaOutboxEvent, event_id)
            assert saved.status == "pending"
            assert saved.attempts == 1
            assert "RuntimeError" in saved.last_error
            assert "broker unavailable" in saved.last_error
            assert saved.locked_by is None
            assert saved.locked_until > datetime.now(timezone.utc)

    finally:
        with TestSessionLocal.begin() as db:
            if event_id is not None:
                db.query(KafkaOutboxEvent).filter(
                    KafkaOutboxEvent.id == event_id
                ).delete(synchronize_session=False)


def test_dispatch_one_recovers_expired_lease(test_engine, monkeypatch):
    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )

    published = []
    monkeypatch.setattr(
        kafka_outbox,
        "publish_kafka_event",
        lambda **kwargs: published.append(kwargs),
    )

    event_id = None

    try:
        with TestSessionLocal.begin() as db:
            event = KafkaOutboxEvent(
                topic="feedback.given",
                event_key="verdict-789",
                event_type="feedback.given",
                aggregate_type="verdict",
                aggregate_id=__import__("uuid").uuid4(),
                payload={"event_id": "event-789"},
                status="pending",
                attempts=1,
                locked_by="old-dispatcher",
                locked_until=datetime(2000, 1, 1, tzinfo=timezone.utc),
            )
            db.add(event)
            db.flush()
            event_id = event.id

        assert kafka_outbox.dispatch_one(TestSessionLocal) is True
        assert len(published) == 1

        with TestSessionLocal() as db:
            saved = db.get(KafkaOutboxEvent, event_id)
            assert saved.status == "published"
            assert saved.attempts == 2
            assert saved.published_at is not None
            assert saved.locked_by is None
            assert saved.locked_until is None
            assert saved.last_error is None

    finally:
        with TestSessionLocal.begin() as db:
            if event_id is not None:
                db.query(KafkaOutboxEvent).filter(
                    KafkaOutboxEvent.id == event_id
                ).delete(synchronize_session=False)

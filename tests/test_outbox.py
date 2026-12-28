from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timezone
from common.models import Document, OutboxEvent
import common.outbox as outbox


def test_dispatch_one_publishes_pending_event(
    test_engine, monkeypatch
):
    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )

    published_jobs = []

    def fake_publish(document_id, file_path):
        published_jobs.append((document_id, file_path))

    monkeypatch.setattr(
        outbox,
        "publish_ingestion_job",
        fake_publish,
    )

    event_id = None
    document_id = None
    file_path = "test_uploads/sample.pdf"

    try:
        with TestSessionLocal.begin() as db:
            document = Document(
                filename="sample.pdf",
                mime_type="application/pdf",
                status="queued",
            )
            db.add(document)
            db.flush()

            document_id = document.id

            event = OutboxEvent(
                event_type="document.ingestion.requested",
                aggregate_id=document_id,
                payload={
                    "document_id": str(document_id),
                    "file_path": file_path,
                },
            )
            db.add(event)
            db.flush()

            event_id = event.id

        result = outbox.dispatch_one(TestSessionLocal, event_id=event_id)

        assert result is True
        assert published_jobs == [
            (str(document_id), file_path)
        ]

        with TestSessionLocal() as db:
            saved_event = db.get(OutboxEvent, event_id)

            assert saved_event.status == "published"
            assert saved_event.published_at is not None
            assert saved_event.attempts == 1
            assert saved_event.locked_by is None
            assert saved_event.locked_until is None
            assert saved_event.last_error is None

    finally:
        with TestSessionLocal.begin() as db:
            if event_id is not None:
                db.query(OutboxEvent).filter(
                    OutboxEvent.id == event_id
                ).delete(synchronize_session=False)

                db.flush()

            if document_id is not None:
                db.query(Document).filter(
                    Document.id == document_id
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

    def fake_publish(document_id, file_path):
        raise RuntimeError("broker unavailable")

    monkeypatch.setattr(
        outbox,
        "publish_ingestion_job",
        fake_publish,
    )

    event_id = None
    document_id = None

    try:
        with TestSessionLocal.begin() as db:
            document = Document(
                filename="failure_sample.pdf",
                mime_type="application/pdf",
                status="queued",
            )
            db.add(document)
            db.flush()

            document_id = document.id

            event = OutboxEvent(
                event_type="document.ingestion.requested",
                aggregate_id=document_id,
                payload={
                    "document_id": str(document_id),
                    "file_path": "test_uploads/failure_sample.pdf",
                },
            )
            db.add(event)
            db.flush()

            event_id = event.id

        result = outbox.dispatch_one(TestSessionLocal, event_id=event_id)

        assert result is True

        with TestSessionLocal() as db:
            saved_event = db.get(OutboxEvent, event_id)

            assert saved_event.status == "pending"
            assert saved_event.attempts == 1
            assert saved_event.last_error == "RuntimeError"
            assert saved_event.locked_by is None
            assert saved_event.locked_until is not None
            assert saved_event.locked_until > datetime.now(timezone.utc)

    finally:
        with TestSessionLocal.begin() as db:
            if event_id is not None:
                db.query(OutboxEvent).filter(
                    OutboxEvent.id == event_id
                ).delete(synchronize_session=False)
                db.flush()

            if document_id is not None:
                db.query(Document).filter(
                    Document.id == document_id
                ).delete(synchronize_session=False)


def test_dispatch_one_recovers_expired_lease(
    test_engine, monkeypatch
):
    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )

    published_jobs = []

    def fake_publish(document_id, file_path):
        published_jobs.append((document_id, file_path))

    monkeypatch.setattr(
        outbox,
        "publish_ingestion_job",
        fake_publish,
    )

    event_id = None
    document_id = None
    file_path = "test_uploads/recovery_sample.pdf"

    try:
        with TestSessionLocal.begin() as db:
            document = Document(
                filename="recovery_sample.pdf",
                mime_type="application/pdf",
                status="queued",
            )
            db.add(document)
            db.flush()

            document_id = document.id

            event = OutboxEvent(
                event_type="document.ingestion.requested",
                aggregate_id=document_id,
                payload={
                    "document_id": str(document_id),
                    "file_path": file_path,
                },
                status="pending",
                attempts=1,
                locked_by="old-dispatcher",
                locked_until=datetime(2000, 1, 1, tzinfo=timezone.utc),
            )
            db.add(event)
            db.flush()

            event_id = event.id

        result = outbox.dispatch_one(TestSessionLocal, event_id=event_id)

        assert result is True
        assert published_jobs == [
            (str(document_id), file_path)
        ]

        with TestSessionLocal() as db:
            saved_event = db.get(OutboxEvent, event_id)

            assert saved_event.status == "published"
            assert saved_event.attempts == 2
            assert saved_event.published_at is not None
            assert saved_event.locked_by is None
            assert saved_event.locked_until is None
            assert saved_event.last_error is None

    finally:
        with TestSessionLocal.begin() as db:
            if event_id is not None:
                db.query(OutboxEvent).filter(
                    OutboxEvent.id == event_id
                ).delete(synchronize_session=False)
                db.flush()

            if document_id is not None:
                db.query(Document).filter(
                    Document.id == document_id
                ).delete(synchronize_session=False)

def test_dispatch_one_publishes_evaluation_event(
    test_engine, monkeypatch
):
    from uuid import uuid4

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )

    published_jobs = []
    verdict_id = uuid4()

    def fake_publish(received_verdict_id):
        published_jobs.append(received_verdict_id)

    monkeypatch.setattr(
        outbox,
        "publish_evaluation_job",
        fake_publish,
    )

    event_id = None

    try:
        with TestSessionLocal.begin() as db:
            event = OutboxEvent(
                event_type="verdict.evaluation.requested",
                aggregate_type="verdict",
                aggregate_id=verdict_id,
                payload={"verdict_id": str(verdict_id)},
            )
            db.add(event)
            db.flush()
            event_id = event.id

        result = outbox.dispatch_one(TestSessionLocal, event_id=event_id)

        assert result is True
        assert published_jobs == [str(verdict_id)]

        with TestSessionLocal() as db:
            saved_event = db.get(OutboxEvent, event_id)
            assert saved_event.status == "published"
            assert saved_event.published_at is not None
            assert saved_event.attempts == 1
            assert saved_event.locked_by is None
            assert saved_event.locked_until is None
            assert saved_event.last_error is None

    finally:
        with TestSessionLocal.begin() as db:
            if event_id is not None:
                db.query(OutboxEvent).filter(
                    OutboxEvent.id == event_id
                ).delete(synchronize_session=False)

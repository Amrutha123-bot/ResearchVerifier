import json
from types import SimpleNamespace
from unittest.mock import MagicMock
import uuid
from services.ingest_worker import worker


def test_successful_job_is_acknowledged(monkeypatch):
    monkeypatch.setattr(
        worker,
        "process_job",
        lambda body: None,
    )

    channel = MagicMock()
    method = SimpleNamespace(delivery_tag=17)

    worker.handle_message(
        channel,
        method,
        None,
        b'{}',
    )

    channel.basic_ack.assert_called_once_with(
        delivery_tag=17
    )
    channel.basic_nack.assert_not_called()


def test_failed_job_is_rejected_without_requeue(monkeypatch):
    def fail_processing(body):
        raise ValueError("Invalid PDF")

    mock_db = MagicMock()
    mock_db.__enter__.return_value = mock_db
    mock_db.get.return_value = None

    monkeypatch.setattr(worker, "process_job", fail_processing)
    monkeypatch.setattr(worker, "SessionLocal", lambda: mock_db)

    channel = MagicMock()
    method = SimpleNamespace(delivery_tag=18)

    message = (
        b'{"document_id": "12345678-1234-5678-1234-567812345678"}'
    )

    worker.handle_message(channel, method, None, message)

    channel.basic_nack.assert_called_once_with(
        delivery_tag=18,
        requeue=False,
    )
    channel.basic_ack.assert_not_called()


def test_already_indexed_document_is_not_processed_again(
    monkeypatch,
    tmp_path,
):
    document_id = "12345678-1234-5678-1234-567812345678"
    pdf_path = tmp_path / "already_indexed.pdf"
    pdf_path.write_bytes(b"%PDF-test")

    document = MagicMock()
    document.status = "indexed"

    mock_db = MagicMock()
    mock_db.__enter__.return_value = mock_db
    mock_db.get.return_value = document

    monkeypatch.setattr(worker, "UPLOAD_DIR", tmp_path)
    monkeypatch.setattr(worker, "SessionLocal", lambda: mock_db)

    index_mock = MagicMock()
    monkeypatch.setattr(worker, "index_pdf", index_mock)

    message = json.dumps({
        "document_id": document_id,
        "file_path": str(pdf_path),
    }).encode()

    worker.process_job(message)

    index_mock.assert_not_called()


def test_retryable_failure_is_published_to_first_retry_queue(
    monkeypatch,
):
    document_id = "12345678-1234-5678-1234-567812345678"

    def fail_processing(body):
        raise worker.ClaimedJobError(
            RuntimeError("Temporary database connection failure"),
            "test-owner-token",
        )

    document = SimpleNamespace(status="indexing")

    mock_db = MagicMock()
    mock_db.__enter__.return_value = mock_db
    mock_db.get.return_value = document

    publish_mock = MagicMock()
    finish_mock = MagicMock(return_value=True)
    monkeypatch.setattr(worker, "finish_document", finish_mock)
    monkeypatch.setattr(worker, "process_job", fail_processing)
    monkeypatch.setattr(worker, "SessionLocal", lambda: mock_db)
    monkeypatch.setattr(worker, "is_retryable_error", lambda error: True)
    monkeypatch.setattr(worker, "publish_retry_message", publish_mock)

    channel = MagicMock()
    method = SimpleNamespace(delivery_tag=19)

    message = json.dumps({
        "document_id": document_id,
        "retry_count": 0,
    }).encode()

    worker.handle_message(channel, method, None, message)

    publish_mock.assert_called_once_with(
        {
            "document_id": document_id,
            "retry_count": 1,
        },
        worker.RETRY_QUEUES[0][0],
    )

    finish_mock.assert_called_once_with(
        mock_db,
        uuid.UUID(document_id),
        "test-owner-token",
        "retrying",
    )

    channel.basic_ack.assert_called_once_with(
        delivery_tag=19
    )
    channel.basic_nack.assert_not_called()


def test_second_retry_uses_thirty_second_queue(monkeypatch):
    document_id = "12345678-1234-5678-1234-567812345678"

    def fail_processing(body):
        raise worker.ClaimedJobError(
            RuntimeError("Temporary failure"),
            "test-owner-token",
        )

    monkeypatch.setattr(worker, "process_job", fail_processing)
    finish_mock = MagicMock(return_value=True)
    monkeypatch.setattr(worker, "finish_document", finish_mock)

    document = SimpleNamespace(status="indexing")
    mock_db = MagicMock()
    mock_db.__enter__.return_value = mock_db
    mock_db.get.return_value = document

    publish_mock = MagicMock()

    monkeypatch.setattr(worker, "SessionLocal", lambda: mock_db)
    monkeypatch.setattr(worker, "is_retryable_error", lambda error: True)
    monkeypatch.setattr(worker, "publish_retry_message", publish_mock)

    channel = MagicMock()
    method = SimpleNamespace(delivery_tag=20)

    message = json.dumps({
        "document_id": document_id,
        "retry_count": 1,
    }).encode()

    worker.handle_message(channel, method, None, message)

    publish_mock.assert_called_once_with(
        {
            "document_id": document_id,
            "retry_count": 2,
        },
        worker.RETRY_QUEUES[1][0],
    )

    channel.basic_ack.assert_called_once_with(delivery_tag=20)
    channel.basic_nack.assert_not_called()


def test_third_retry_uses_sixty_second_queue(monkeypatch):
    document_id = "12345678-1234-5678-1234-567812345678"

    monkeypatch.setattr(
        worker,
        "process_job",
        lambda body: (_ for _ in ()).throw(
            RuntimeError("Temporary failure")
        ),
    )

    document = SimpleNamespace(status="indexing")
    mock_db = MagicMock()
    mock_db.__enter__.return_value = mock_db
    mock_db.get.return_value = document

    publish_mock = MagicMock()

    monkeypatch.setattr(worker, "SessionLocal", lambda: mock_db)
    monkeypatch.setattr(worker, "is_retryable_error", lambda error: True)
    monkeypatch.setattr(worker, "publish_retry_message", publish_mock)

    channel = MagicMock()
    method = SimpleNamespace(delivery_tag=21)

    message = json.dumps({
        "document_id": document_id,
        "retry_count": 2,
    }).encode()

    worker.handle_message(channel, method, None, message)

    publish_mock.assert_called_once_with(
        {
            "document_id": document_id,
            "retry_count": 3,
        },
        worker.RETRY_QUEUES[2][0],
    )

    channel.basic_ack.assert_called_once_with(delivery_tag=21)
    channel.basic_nack.assert_not_called()


def test_exhausted_retries_are_sent_to_dlq(monkeypatch):
    document_id = "12345678-1234-5678-1234-567812345678"

    def fail_processing(body):
        raise worker.ClaimedJobError(
            RuntimeError("Temporary failure"),
            "test-owner-token",
        )

    monkeypatch.setattr(worker, "process_job", fail_processing)

    document = SimpleNamespace(status="retrying")
    mock_db = MagicMock()
    mock_db.__enter__.return_value = mock_db
    mock_db.get.return_value = document

    publish_mock = MagicMock()
    finish_mock = MagicMock(return_value=True)
    monkeypatch.setattr(worker, "finish_document", finish_mock)
    monkeypatch.setattr(worker, "SessionLocal", lambda: mock_db)
    monkeypatch.setattr(worker, "is_retryable_error", lambda error: True)
    monkeypatch.setattr(worker, "publish_retry_message", publish_mock)

    channel = MagicMock()
    method = SimpleNamespace(delivery_tag=22)

    message = json.dumps({
        "document_id": document_id,
        "retry_count": worker.MAX_RETRIES,
    }).encode()

    worker.handle_message(channel, method, None, message)

    finish_mock.assert_called_once_with(
        mock_db,
        uuid.UUID(document_id),
        "test-owner-token",
        "failed",
    )
    publish_mock.assert_not_called()

    channel.basic_nack.assert_called_once_with(
        delivery_tag=22,
        requeue=False,
    )
    channel.basic_ack.assert_not_called()


def test_retry_publish_failure_requeues_original_message(monkeypatch):
    document_id = "12345678-1234-5678-1234-567812345678"

    monkeypatch.setattr(
        worker,
        "process_job",
        lambda body: (_ for _ in ()).throw(
            RuntimeError("Temporary processing failure")
        ),
    )

    document = SimpleNamespace(status="indexing")
    mock_db = MagicMock()
    mock_db.__enter__.return_value = mock_db
    mock_db.get.return_value = document

    publish_mock = MagicMock(
        side_effect=RuntimeError("RabbitMQ unavailable")
    )

    monkeypatch.setattr(worker, "SessionLocal", lambda: mock_db)
    monkeypatch.setattr(worker, "is_retryable_error", lambda error: True)
    monkeypatch.setattr(worker, "publish_retry_message", publish_mock)

    channel = MagicMock()
    method = SimpleNamespace(delivery_tag=23)

    message = json.dumps({
        "document_id": document_id,
        "retry_count": 0,
    }).encode()

    worker.handle_message(channel, method, None, message)

    publish_mock.assert_called_once()

    channel.basic_nack.assert_called_once_with(
        delivery_tag=23,
        requeue=True,
    )
    channel.basic_ack.assert_not_called()

def test_active_lease_is_scheduled_without_consuming_retry_budget(
    monkeypatch,
):
    document_id = "12345678-1234-5678-1234-567812345678"

    def fail_processing(body):
        raise worker.ActiveLeaseError("Another worker owns the lease.")

    recovery_mock = MagicMock()
    finish_mock = MagicMock()
    retry_check_mock = MagicMock(return_value=True)

    monkeypatch.setattr(worker, "process_job", fail_processing)
    monkeypatch.setattr(
        worker,
        "publish_lease_recovery_message",
        recovery_mock,
    )
    monkeypatch.setattr(worker, "finish_document", finish_mock)
    monkeypatch.setattr(
        worker,
        "is_retryable_error",
        retry_check_mock,
    )

    channel = MagicMock()
    method = SimpleNamespace(delivery_tag=24)

    payload = {
        "document_id": document_id,
        "file_path": "uploads/test.pdf",
        "retry_count": 2,
    }

    message = json.dumps(payload).encode()

    worker.handle_message(channel, method, None, message)

    recovery_mock.assert_called_once_with(payload)
    finish_mock.assert_not_called()
    retry_check_mock.assert_not_called()

    channel.basic_ack.assert_called_once_with(delivery_tag=24)
    channel.basic_nack.assert_not_called()

def test_lease_recovery_publish_failure_requeues_original_message(
    monkeypatch,
):
    def fail_processing(body):
        raise worker.ActiveLeaseError("Another worker owns the lease.")

    recovery_mock = MagicMock(
        side_effect=RuntimeError("RabbitMQ unavailable")
    )

    monkeypatch.setattr(worker, "process_job", fail_processing)
    monkeypatch.setattr(
        worker,
        "publish_lease_recovery_message",
        recovery_mock,
    )

    channel = MagicMock()
    method = SimpleNamespace(delivery_tag=25)

    message = json.dumps({
        "document_id": "12345678-1234-5678-1234-567812345678",
        "retry_count": 1,
    }).encode()

    worker.handle_message(channel, method, None, message)

    recovery_mock.assert_called_once()

    channel.basic_nack.assert_called_once_with(
        delivery_tag=25,
        requeue=True,
    )
    channel.basic_ack.assert_not_called()
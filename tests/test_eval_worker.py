import json
from types import SimpleNamespace
from unittest.mock import MagicMock

from services.eval_worker import worker


def test_successful_evaluation_is_acknowledged(monkeypatch):
    evaluate = MagicMock(return_value=True)
    monkeypatch.setattr(worker, "evaluate_verdict", evaluate)

    channel = MagicMock()
    method = SimpleNamespace(delivery_tag=17)
    message = json.dumps({"verdict_id": "12345678-1234-5678-1234-567812345678"}).encode()

    worker.handle_message(channel, method, None, message)

    evaluate.assert_called_once_with("12345678-1234-5678-1234-567812345678")
    channel.basic_ack.assert_called_once_with(delivery_tag=17)
    channel.basic_nack.assert_not_called()


def test_transient_failure_is_sent_to_first_retry_queue(monkeypatch):
    monkeypatch.setattr(
        worker,
        "evaluate_verdict",
        MagicMock(side_effect=RuntimeError("Temporary failure")),
    )
    publish = MagicMock()
    monkeypatch.setattr(worker, "publish_evaluation_retry_message", publish)

    channel = MagicMock()
    method = SimpleNamespace(delivery_tag=18)
    message = json.dumps({"verdict_id": "12345678-1234-5678-1234-567812345678"}).encode()

    worker.handle_message(channel, method, None, message)

    publish.assert_called_once_with(
        {
            "verdict_id": "12345678-1234-5678-1234-567812345678",
            "retry_count": 1,
        },
        worker.EVALUATION_RETRY_QUEUES[0][0],
    )
    channel.basic_ack.assert_called_once_with(delivery_tag=18)
    channel.basic_nack.assert_not_called()


def test_retry_publish_failure_requeues_original_message(monkeypatch):
    monkeypatch.setattr(
        worker,
        "evaluate_verdict",
        MagicMock(side_effect=RuntimeError("Temporary failure")),
    )
    monkeypatch.setattr(
        worker,
        "publish_evaluation_retry_message",
        MagicMock(side_effect=RuntimeError("RabbitMQ unavailable")),
    )

    channel = MagicMock()
    method = SimpleNamespace(delivery_tag=19)
    message = json.dumps({"verdict_id": "12345678-1234-5678-1234-567812345678"}).encode()

    worker.handle_message(channel, method, None, message)

    channel.basic_nack.assert_called_once_with(
        delivery_tag=19,
        requeue=True,
    )
    channel.basic_ack.assert_not_called()


def test_exhausted_retries_send_message_to_dlq(monkeypatch):
    monkeypatch.setattr(
        worker,
        "evaluate_verdict",
        MagicMock(side_effect=RuntimeError("Permanent failure")),
    )
    publish = MagicMock()
    monkeypatch.setattr(worker, "publish_evaluation_retry_message", publish)

    channel = MagicMock()
    method = SimpleNamespace(delivery_tag=20)
    message = json.dumps({
        "verdict_id": "12345678-1234-5678-1234-567812345678",
        "retry_count": len(worker.EVALUATION_RETRY_QUEUES),
    }).encode()

    worker.handle_message(channel, method, None, message)

    publish.assert_not_called()
    channel.basic_nack.assert_called_once_with(
        delivery_tag=20,
        requeue=False,
    )
    channel.basic_ack.assert_not_called()


def test_malformed_message_is_rejected_without_requeue(monkeypatch):
    evaluate = MagicMock()
    monkeypatch.setattr(worker, "evaluate_verdict", evaluate)

    channel = MagicMock()
    method = SimpleNamespace(delivery_tag=21)

    worker.handle_message(channel, method, None, b"not-json")

    evaluate.assert_not_called()
    channel.basic_nack.assert_called_once_with(
        delivery_tag=21,
        requeue=False,
    )
    channel.basic_ack.assert_not_called()

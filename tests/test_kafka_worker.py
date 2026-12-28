import pytest

import services.kafka_worker.worker as worker


class FakeMessage:
    topic = "claim.submitted"
    partition = 0
    offset = 12
    key = "claim-123"
    value = {"event_id": "event-123", "claim_id": "claim-123"}


class FakeConsumer:
    def __init__(self):
        self.commits = 0
        self.closed = False

    def __iter__(self):
        yield FakeMessage()
        raise KeyboardInterrupt()

    def commit(self):
        self.commits += 1

    def close(self):
        self.closed = True


class FakeFuture:
    def get(self, timeout):
        return None


class FakeProducer:
    def __init__(self, fail=False):
        self.records = []
        self.fail = fail
        self.closed = False

    def send(self, topic, key, value):
        self.records.append((topic, key, value))
        if self.fail:
            raise RuntimeError("DLQ broker unavailable")
        return FakeFuture()

    def flush(self, timeout):
        pass

    def close(self, timeout):
        self.closed = True


def prepare_worker(monkeypatch, processor, producer=None):
    consumer = FakeConsumer()
    producer = producer or FakeProducer()

    monkeypatch.setattr(worker, "ENABLE_KAFKA", True)
    monkeypatch.setattr(worker, "build_consumer", lambda: consumer)
    monkeypatch.setattr(worker, "build_dlq_producer", lambda: producer)
    monkeypatch.setattr(worker, "process_claim_event", processor)
    monkeypatch.setattr(worker.signal, "signal", lambda *args: None)
    monkeypatch.setattr(worker.time, "sleep", lambda seconds: None)

    return consumer, producer


def test_successful_processing_commits_offset(monkeypatch):
    consumer, producer = prepare_worker(
        monkeypatch,
        lambda **kwargs: True,
    )

    with pytest.raises(KeyboardInterrupt):
        worker.run_worker()

    assert consumer.commits == 1
    assert consumer.closed is True
    assert producer.closed is True
    assert producer.records == []


def test_failed_processing_retries_then_publishes_to_dlq(monkeypatch):
    attempts = []

    def fail_processing(**kwargs):
        attempts.append(kwargs)
        raise RuntimeError("temporary processing failure")

    consumer, producer = prepare_worker(monkeypatch, fail_processing)

    with pytest.raises(KeyboardInterrupt):
        worker.run_worker()

    assert len(attempts) == worker.MAX_ATTEMPTS
    assert consumer.commits == 1
    assert len(producer.records) == 1

    topic, key, record = producer.records[0]
    assert topic == worker.DLQ_TOPIC
    assert key == "claim-123"
    assert record["original_offset"] == 12
    assert record["attempts"] == worker.MAX_ATTEMPTS
    assert record["error_type"] == "RuntimeError"


def test_dlq_publish_failure_does_not_commit_offset(monkeypatch):
    def fail_processing(**kwargs):
        raise ValueError("invalid event")

    producer = FakeProducer(fail=True)
    consumer, producer = prepare_worker(
        monkeypatch,
        fail_processing,
        producer,
    )

    with pytest.raises(RuntimeError, match="DLQ broker unavailable"):
        worker.run_worker()

    assert consumer.commits == 0
    assert consumer.closed is True
    assert producer.closed is True

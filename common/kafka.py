import json
import logging
import os
from threading import Lock

from kafka import KafkaProducer

from common.config import (
    KAFKA_BOOTSTRAP_SERVERS,
    ENABLE_KAFKA,
    KAFKA_CLIENT_CONFIG,
)

logger = logging.getLogger(__name__)

_producer = None
_producer_lock = Lock()


def get_kafka_producer():
    global _producer

    if not ENABLE_KAFKA:
        raise RuntimeError("Kafka integration is disabled.")

    if _producer is None:
        with _producer_lock:
            if _producer is None:
                _producer = KafkaProducer(
                    **KAFKA_CLIENT_CONFIG,
                    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS.split(","),
                    acks="all",
                    retries=5,
                    max_in_flight_requests_per_connection=1,
                    value_serializer=lambda value: json.dumps(
                        value, separators=(",", ":")
                    ).encode("utf-8"),
                    key_serializer=lambda key: key.encode("utf-8"),
                    request_timeout_ms=30000,
                    max_block_ms=15000,
                )
                logger.info(
                    "Kafka producer initialized: %s",
                    KAFKA_BOOTSTRAP_SERVERS,
                )

    return _producer


def publish_kafka_event(topic: str, event_key: str, payload: dict):
    if not topic or not event_key:
        raise ValueError("Kafka topic and event key are required.")

    if not isinstance(payload, dict):
        raise TypeError("Kafka event payload must be a dictionary.")

    producer = get_kafka_producer()
    future = producer.send(topic, key=event_key, value=payload)
    metadata = future.get(timeout=30)

    logger.info(
        "Kafka event published: topic=%s partition=%s offset=%s key=%s",
        metadata.topic,
        metadata.partition,
        metadata.offset,
        event_key,
    )

    return metadata


def close_kafka_producer():
    global _producer

    with _producer_lock:
        if _producer is not None:
            _producer.flush(timeout=10)
            _producer.close(timeout=10)
            _producer = None
            logger.info("Kafka producer closed.")

import json
import logging
import signal
import time

from kafka import KafkaConsumer, KafkaProducer

from common.config import (
    ENABLE_KAFKA,
    KAFKA_BOOTSTRAP_SERVERS,
    KAFKA_CLIENT_CONFIG,
)
from services.kafka_worker.processor import mark_claim_failed, process_claim_event

logger = logging.getLogger(__name__)

TOPIC = "claim.submitted"
DLQ_TOPIC = "claim.submitted.dlq"
GROUP_ID = "research-verifier-claim-workers"
MAX_ATTEMPTS = 3


def build_consumer() -> KafkaConsumer:
    return KafkaConsumer(
        TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS.split(","),
        **KAFKA_CLIENT_CONFIG,
        group_id=GROUP_ID,
        enable_auto_commit=False,
        auto_offset_reset="earliest",
        value_deserializer=lambda value: json.loads(value.decode("utf-8")),
        key_deserializer=lambda key: key.decode("utf-8") if key else None,
        max_poll_records=1,
        consumer_timeout_ms=1000,
    )


def build_dlq_producer() -> KafkaProducer:
    return KafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS.split(","),
        acks="all",
        retries=5,
        **KAFKA_CLIENT_CONFIG,
        max_in_flight_requests_per_connection=1,
        value_serializer=lambda value: json.dumps(
            value, separators=(",", ":")
        ).encode("utf-8"),
        key_serializer=lambda key: key.encode("utf-8"),
        request_timeout_ms=30000,
        max_block_ms=15000,
    )


def run_worker() -> None:
    if not ENABLE_KAFKA:
        raise RuntimeError("Kafka integration is disabled.")

    consumer = build_consumer()
    dlq_producer = build_dlq_producer()
    stopping = False

    def request_shutdown(signum, frame):
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGINT, request_shutdown)
    signal.signal(signal.SIGTERM, request_shutdown)

    logger.info("Kafka worker listening on topic %s", TOPIC)

    try:
        while not stopping:
            for message in consumer:
                if stopping:
                    break

                for attempt in range(1, MAX_ATTEMPTS + 1):
                    try:
                        processed = process_claim_event(
                            payload=message.value,
                            topic=message.topic,
                            partition=message.partition,
                            offset=message.offset,
                        )

                        consumer.commit()
                        logger.info(
                            "Kafka offset committed: partition=%s "
                            "offset=%s processed=%s",
                            message.partition,
                            message.offset,
                            processed,
                        )
                        break

                    except Exception as exc:
                        logger.exception(
                            "Claim event failed: attempt=%s/%s "
                            "partition=%s offset=%s",
                            attempt,
                            MAX_ATTEMPTS,
                            message.partition,
                            message.offset,
                        )

                        if attempt < MAX_ATTEMPTS:
                            time.sleep(2 ** attempt)
                            continue

                        dlq_record = {
                            "original_topic": message.topic,
                            "original_partition": message.partition,
                            "original_offset": message.offset,
                            "original_key": message.key,
                            "original_payload": message.value,
                            "error_type": type(exc).__name__,
                            "error_message": str(exc)[:1000],
                            "attempts": MAX_ATTEMPTS,
                        }

                        # Wait for broker acknowledgement before committing
                        # the original event's offset.
                        dlq_producer.send(
                            DLQ_TOPIC,
                            key=message.key or str(message.offset),
                            value=dlq_record,
                        ).get(timeout=30)

                        mark_claim_failed(message.value)
                        consumer.commit()
                        logger.error(
                            "Event moved to DLQ: partition=%s offset=%s",
                            message.partition,
                            message.offset,
                        )
                        break

    finally:
        consumer.close()
        dlq_producer.flush(timeout=10)
        dlq_producer.close(timeout=10)
        logger.info("Kafka worker stopped.")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    run_worker()

import pika
from common.config import RABBITMQ_URL

import json
from common.document_leases import DEFAULT_LEASE_SECONDS


def get_connection():
    params = pika.URLParameters(RABBITMQ_URL)
    params.connection_attempts = 1
    params.socket_timeout = 5
    params.stack_timeout = 10
    params.blocked_connection_timeout = 5

    return pika.BlockingConnection(params)


def check_rabbitmq():
    connection = get_connection()

    try:
        return connection.is_open
    finally:
        connection.close()

INGEST_QUEUE = "document_ingestion"
INGEST_DLX = "document_ingestion_dlx"
INGEST_DLQ = "document_ingestion_dlq"

LEASE_RECOVERY_QUEUE = "document_ingestion_lease_recovery"
LEASE_RECOVERY_TTL_MS = (DEFAULT_LEASE_SECONDS + 10) * 1000

RETRY_QUEUES = [
    ("document_ingestion_retry_10s", 10_000),
    ("document_ingestion_retry_30s", 30_000),
    ("document_ingestion_retry_60s", 60_000),
]

def declare_ingestion_topology(channel):
    """Declare durable ingestion and dead-letter queues."""

    channel.exchange_declare(
        exchange=INGEST_DLX,
        exchange_type="direct",
        durable=True,
    )

    channel.queue_declare(
        queue=INGEST_DLQ,
        durable=True,
    )

    channel.queue_bind(
        queue=INGEST_DLQ,
        exchange=INGEST_DLX,
        routing_key=INGEST_DLQ,
    )

    channel.queue_declare(
        queue=INGEST_QUEUE,
        durable=True,
        arguments={
            "x-dead-letter-exchange": INGEST_DLX,
            "x-dead-letter-routing-key": INGEST_DLQ,
        },
    )
    for queue_name, ttl in RETRY_QUEUES:
        channel.queue_declare(
            queue=queue_name,
            durable=True,
            arguments={
                "x-message-ttl": ttl,
                "x-dead-letter-exchange": "",
                "x-dead-letter-routing-key": INGEST_QUEUE,
            },
        )
    channel.queue_declare(
        queue=LEASE_RECOVERY_QUEUE,
        durable=True,
        arguments={
            "x-message-ttl": LEASE_RECOVERY_TTL_MS,
            "x-dead-letter-exchange": "",
            "x-dead-letter-routing-key": INGEST_QUEUE,
        },
    )


def publish_ingestion_job(document_id: str, file_path: str) -> None:
    """Publish a persistent PDF ingestion job to RabbitMQ."""
    connection = get_connection()

    try:
        channel = connection.channel()

        declare_ingestion_topology(channel)

        channel.confirm_delivery()

        message = {
            "document_id": document_id,
            "file_path": file_path,
        }

        channel.basic_publish(
            exchange="",
            routing_key=INGEST_QUEUE,
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
            ),
            mandatory=True,
        )
    finally:
        if connection.is_open:
            connection.close()
def publish_retry_message(payload: dict, retry_queue: str) -> None:
    """Publish a persistent message to a delayed retry queue."""

    allowed_queues = {queue_name for queue_name, _ in RETRY_QUEUES}

    if retry_queue not in allowed_queues:
        raise ValueError(f"Invalid retry queue: {retry_queue}")

    connection = get_connection()

    try:
        channel = connection.channel()
        declare_ingestion_topology(channel)
        channel.confirm_delivery()

        channel.basic_publish(
            exchange="",
            routing_key=retry_queue,
            body=json.dumps(payload),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
            ),
            mandatory=True,
        )

    finally:
        if connection.is_open:
            connection.close()

def publish_lease_recovery_message(payload: dict) -> None:
    """Publish a persistent message for delayed lease recovery."""

    connection = get_connection()

    try:
        channel = connection.channel()
        declare_ingestion_topology(channel)
        channel.confirm_delivery()

        channel.basic_publish(
            exchange="",
            routing_key=LEASE_RECOVERY_QUEUE,
            body=json.dumps(payload),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
            ),
            mandatory=True,
        )


    finally:
        if connection.is_open:
            connection.close()
EVALUATION_QUEUE = "verdict_evaluation"







EVALUATION_QUEUE = "verdict_evaluation"
EVALUATION_DLX = "verdict_evaluation_dlx"
EVALUATION_DLQ = "verdict_evaluation_dlq"

EVALUATION_RETRY_QUEUES = [
    ("verdict_evaluation_retry_10s", 10_000),
    ("verdict_evaluation_retry_30s", 30_000),
    ("verdict_evaluation_retry_60s", 60_000),
]


def declare_evaluation_topology(channel):
    """Declare durable evaluation, retry, and dead-letter queues."""

    channel.exchange_declare(
        exchange=EVALUATION_DLX,
        exchange_type="direct",
        durable=True,
    )

    channel.queue_declare(queue=EVALUATION_DLQ, durable=True)
    channel.queue_bind(
        queue=EVALUATION_DLQ,
        exchange=EVALUATION_DLX,
        routing_key=EVALUATION_DLQ,
    )

    channel.queue_declare(
        queue=EVALUATION_QUEUE,
        durable=True,
        arguments={
            "x-dead-letter-exchange": EVALUATION_DLX,
            "x-dead-letter-routing-key": EVALUATION_DLQ,
        },
    )

    for queue_name, delay_ms in EVALUATION_RETRY_QUEUES:
        channel.queue_declare(
            queue=queue_name,
            durable=True,
            arguments={
                "x-message-ttl": delay_ms,
                "x-dead-letter-exchange": "",
                "x-dead-letter-routing-key": EVALUATION_QUEUE,
            },
        )


def publish_evaluation_job(verdict_id: str) -> None:
    """Publish a persistent verdict evaluation job to RabbitMQ."""

    connection = get_connection()

    try:
        channel = connection.channel()
        declare_evaluation_topology(channel)
        channel.confirm_delivery()

        message = {"verdict_id": str(verdict_id)}

        channel.basic_publish(
            exchange="",
            routing_key=EVALUATION_QUEUE,
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
            ),
            mandatory=True,
        )
    finally:
        if connection.is_open:
            connection.close()


def publish_evaluation_retry_message(
    payload: dict,
    retry_queue: str,
) -> None:
    """Publish a persistent evaluation message to a validated retry queue."""

    allowed_queues = {
        queue_name for queue_name, _ in EVALUATION_RETRY_QUEUES
    }

    if retry_queue not in allowed_queues:
        raise ValueError(f"Invalid evaluation retry queue: {retry_queue}")

    connection = get_connection()

    try:
        channel = connection.channel()
        declare_evaluation_topology(channel)
        channel.confirm_delivery()

        channel.basic_publish(
            exchange="",
            routing_key=retry_queue,
            body=json.dumps(payload),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
            ),
            mandatory=True,
        )
    finally:
        if connection.is_open:
            connection.close()
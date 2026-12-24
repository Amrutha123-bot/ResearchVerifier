import pika
from common.config import RABBITMQ_URL

import json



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


import json
import logging
import uuid
from pathlib import Path

import pika

from common.config import ROOT_DIR
from common.database import SessionLocal
from common.models import Document
from common.mq import (
    INGEST_QUEUE,
    declare_ingestion_topology,
    get_connection,
)
from services.ingest_worker.indexer import index_pdf


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)

UPLOAD_DIR = (ROOT_DIR / "data" / "uploads").resolve()


def process_job(message: bytes) -> None:
    payload = json.loads(message)

    document_id = uuid.UUID(payload["document_id"])
    pdf_path = Path(payload["file_path"]).resolve()

    # Only allow files from the shared uploads directory.
    if not pdf_path.is_relative_to(UPLOAD_DIR):
        raise ValueError("PDF path is outside the uploads directory.")

    if not pdf_path.is_file() or pdf_path.suffix.lower() != ".pdf":
        raise FileNotFoundError("Uploaded PDF was not found.")

    with SessionLocal() as db:
        document = db.get(Document, document_id)

        if document is None:
            raise ValueError(f"Document {document_id} does not exist.")

        document.status = "indexing"
        db.commit()

        index_pdf(
            pdf_path,
            db,
            document_id=document_id,
        )


def handle_message(channel, method, properties, body):
    try:
        process_job(body)
        channel.basic_ack(delivery_tag=method.delivery_tag)
        logger.info("Ingestion job completed successfully.")

    except Exception:
        logger.exception("Ingestion job failed.")

        # Mark the document as failed when possible.
        try:
            payload = json.loads(body)
            document_id = uuid.UUID(payload["document_id"])

            with SessionLocal() as db:
                document = db.get(Document, document_id)
                if document is not None:
                    document.status = "failed"
                    db.commit()
        except Exception:
            logger.exception("Could not update document failure status.")

        # Reject the failed message without requeueing it.
        # RabbitMQ routes it to the configured dead-letter queue.
        channel.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=False,
        )


def main():
    connection = get_connection()
    channel = connection.channel()

    declare_ingestion_topology(channel)

    channel.basic_qos(prefetch_count=1)

    channel.basic_consume(
        queue=INGEST_QUEUE,
        on_message_callback=handle_message,
        auto_ack=False,
    )

    logger.info("Ingestion worker is waiting for jobs.")

    try:
        channel.start_consuming()
    finally:
        if connection.is_open:
            connection.close()


if __name__ == "__main__":
    main()

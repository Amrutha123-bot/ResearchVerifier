import json
import logging
import uuid
from pathlib import Path

import pika

from services.ingest_worker.errors import (
    ActiveLeaseError,
    LeaseLostError,
    is_retryable_error,
)
from common.config import ROOT_DIR
from common.database import SessionLocal
from common.models import Document
from common.mq import (
    INGEST_QUEUE,
    RETRY_QUEUES,
    declare_ingestion_topology,
    get_connection,
    publish_retry_message,
    publish_lease_recovery_message,
)
from common.document_leases import (
    claim_document,
    finish_document,
)
from services.ingest_worker.indexer import index_pdf

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)

UPLOAD_DIR = (ROOT_DIR / "data" / "uploads").resolve()
MAX_RETRIES = len(RETRY_QUEUES)
class ClaimedJobError(Exception):
    """Preserve the original error and lease token after a claimed job fails."""

    def __init__(self, original_error: Exception, owner_token: str):
        self.original_error = original_error
        self.owner_token = owner_token
        super().__init__(str(original_error))

def process_job(message: bytes) -> str | None:
    payload = json.loads(message)

    if not isinstance(payload, dict):
        raise ValueError("Message payload must be a JSON object.")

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

        if document.status == "indexed":
            logger.info(
                "Document %s is already indexed. Skipping duplicate job.",
                document_id,
            )
            return None

        owner_token = claim_document(db, document_id)

        if owner_token is None:
            raise ActiveLeaseError(
                f"Could not claim document {document_id}; "
                "another worker may own an active lease."
            )

        try:
            index_pdf(
                pdf_path,
                db,
                document_id=document_id,
                owner_token=owner_token,
            )

            if not finish_document(
                db,
                document_id,
                owner_token,
                "indexed",
            ):
                raise LeaseLostError(
                    f"Lost lease before completing document {document_id}."
                )

            logger.info(
                "Document %s indexed successfully.",
                document_id,
            )

            return owner_token

        except Exception as error:
            raise ClaimedJobError(error, owner_token) from error


def handle_message(channel, method, properties, body):
    try:
        process_job(body)

    except Exception as caught_error:
        logger.exception("Ingestion job failed.")

        owner_token = None

        if isinstance(caught_error, ClaimedJobError):
            owner_token = caught_error.owner_token
            error = caught_error.original_error
        else:
            error = caught_error

        lease_was_lost = isinstance(error, LeaseLostError)

        # Validate retry metadata.
        try:
            payload = json.loads(body)

            if not isinstance(payload, dict):
                raise ValueError("Message payload must be a JSON object.")

            document_id = uuid.UUID(payload["document_id"])
            retry_count = payload.get("retry_count", 0)

            if (
                isinstance(retry_count, bool)
                or not isinstance(retry_count, int)
                or retry_count < 0
                or retry_count > MAX_RETRIES
            ):
                raise ValueError("Invalid retry_count in message.")

        except Exception:
            logger.exception("Invalid ingestion message. Sending to DLQ.")
            channel.basic_nack(
                delivery_tag=method.delivery_tag,
                requeue=False,
            )
            return

        # Temporary failures get another attempt if available.
        # Active leases require delayed recovery, not ordinary retries.
        if isinstance(error, ActiveLeaseError):
            try:
                # Publish the unchanged payload before acknowledging.
                publish_lease_recovery_message(payload)

            except Exception:
                logger.exception(
                    "Lease recovery scheduling failed. "
                    "Requeueing original message."
                )
                channel.basic_nack(
                    delivery_tag=method.delivery_tag,
                    requeue=True,
                )
                return

            logger.warning(
                "Document %s has an active lease. "
                "Scheduled delayed recovery without consuming retry budget.",
                document_id,
            )

            channel.basic_ack(delivery_tag=method.delivery_tag)
            return

        if is_retryable_error(error) and retry_count < MAX_RETRIES:
            retry_queue = RETRY_QUEUES[retry_count][0]

            retry_payload = {
                **payload,
                "retry_count": retry_count + 1,
            }

            try:
                # Publish the retry before acknowledging the original.
                publish_retry_message(
                    retry_payload,
                    retry_queue,
                )

                # Only the current lease owner may change document state.
                if owner_token is not None and not lease_was_lost:
                    with SessionLocal() as db:
                        finished = finish_document(
                            db,
                            document_id,
                            owner_token,
                            "retrying",
                        )

                    if not finished:
                        raise LeaseLostError(
                            f"Lost lease while scheduling retry for "
                            f"document {document_id}."
                        )

            except Exception:
                logger.exception(
                    "Retry scheduling or lease finalization failed. "
                    "Requeueing original message."
                )
                channel.basic_nack(
                    delivery_tag=method.delivery_tag,
                    requeue=True,
                )
                return

            logger.warning(
                "Document %s scheduled for retry %s/%s using %s.",
                document_id,
                retry_count + 1,
                MAX_RETRIES,
                retry_queue,
            )

            channel.basic_ack(delivery_tag=method.delivery_tag)
            return

        # Permanent failures or exhausted retries.
        if owner_token is not None and not lease_was_lost:
            try:
                with SessionLocal() as db:
                    finished = finish_document(
                        db,
                        document_id,
                        owner_token,
                        "failed",
                    )

                if not finished:
                    raise LeaseLostError(
                        f"Lost lease while finalizing failed document "
                        f"{document_id}."
                    )

            except Exception:
                logger.exception(
                    "Could not safely finalize failed document. "
                    "Requeueing original message."
                )
                channel.basic_nack(
                    delivery_tag=method.delivery_tag,
                    requeue=True,
                )
                return

        logger.error(
            "Document %s permanently failed or exhausted all retries.",
            document_id,
        )

        channel.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=False,
        )

    else:
        channel.basic_ack(delivery_tag=method.delivery_tag)
        logger.info("Ingestion job completed successfully.")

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

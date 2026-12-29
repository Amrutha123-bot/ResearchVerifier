"""Shared database persistence for document ingestion."""

from pathlib import Path
from uuid import UUID

from sqlalchemy.orm import Session

from common.models import Document, OutboxEvent


def create_document_ingestion_records(
    db: Session,
    document_id: UUID,
    filename: str,
    file_path: str | Path,
) -> tuple[Document, OutboxEvent]:
    """Add a queued document and its transactional outbox event."""

    destination = Path(file_path)

    document = Document(
        id=document_id,
        filename=filename,
        mime_type="application/pdf",
        status="queued",
    )
    db.add(document)
    db.flush()

    event = OutboxEvent(
        event_type="document.ingestion.requested",
        aggregate_id=document_id,
        payload={
            "document_id": str(document_id),
            "file_path": str(destination),
        },
    )
    db.add(event)
    db.flush()

    return document, event

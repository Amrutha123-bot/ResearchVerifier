"""Execution of approved MCP write actions."""
import base64
import binascii
import os
from pathlib import Path
from uuid import UUID, uuid4, uuid5, NAMESPACE_URL

from sqlalchemy import select, update

from common.config import ROOT_DIR
from common.database import SessionLocal
from common.document_ingestion import create_document_ingestion_records
from common.models import (
    Claim,
    Document,
    KafkaOutboxEvent,
    OutboxEvent,
    PendingAction,
    PendingActionStatus,
    Submission,
    Verdict,
    VerdictLabel,
    utc_now,
)
from common.qdrant_client import delete_document_vectors

UPLOAD_DIR = ROOT_DIR / "data" / "uploads"
MAX_FILE_SIZE = 25 * 1024 * 1024

def _execute_add_document(db, action: PendingAction) -> dict:
    payload = action.payload or {}
    filename = payload.get("filename")
    content_base64 = payload.get("content_base64")

    if not isinstance(filename, str) or not filename.strip():
        raise ValueError("Stored action has an invalid filename.")

    safe_filename = Path(filename).name
    if not safe_filename.lower().endswith(".pdf"):
        raise ValueError("Stored action filename must be a PDF.")

    if not isinstance(content_base64, str) or not content_base64.strip():
        raise ValueError("Stored action has no PDF content.")

    try:
        content = base64.b64decode(content_base64, validate=True)
    except (binascii.Error, ValueError):
        raise ValueError("Stored action contains invalid base64 data.") from None

    if not content or len(content) > MAX_FILE_SIZE:
        raise ValueError("PDF must be between 1 byte and 25 MB.")

    if not content.startswith(b"%PDF-"):
        raise ValueError("Stored content is not a valid PDF.")

    # Stable ID makes retries refer to the same document.
    document_id = uuid5(NAMESPACE_URL, f"mcp-action:{action.id}")
    destination = UPLOAD_DIR / f"{document_id}.pdf"

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    existing_document = db.scalar(
        select(Document).where(Document.id == document_id)
    )

    if destination.exists():
        if destination.read_bytes() != content:
            raise ValueError("Existing document file does not match this action.")
    else:
        temporary_path = destination.with_name(
            f"{destination.stem}.{action.id.hex}.tmp"
        )
        try:
            temporary_path.write_bytes(content)
            os.replace(temporary_path, destination)
        finally:
            if temporary_path.exists():
                temporary_path.unlink()

    if existing_document is None:
        create_document_ingestion_records(
            db,
            document_id,
            safe_filename,
            destination,
        )

    return {
        "document_id": str(document_id),
        "filename": safe_filename,
        "status": "queued",
    }

def _execute_delete_document(db, action: PendingAction) -> dict:
    payload = action.payload or {}

    try:
        document_id = UUID(str(payload.get("document_id")))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("Stored action has an invalid document ID.") from None

    document = db.scalar(
        select(Document)
        .where(Document.id == document_id)
        .with_for_update()
    )

    if document is None:
        return {"document_id": str(document_id), "status": "already_deleted"}

    now = utc_now()

    if (
        document.processing_lease_expires_at is not None
        and document.processing_lease_expires_at > now
    ):
        raise ValueError("Cannot delete a document while its worker lease is active.")

    events = db.scalars(
        select(OutboxEvent)
        .where(
            OutboxEvent.aggregate_id == document_id,
            OutboxEvent.event_type == "document.ingestion.requested",
            OutboxEvent.status == "pending",
        )
        .with_for_update()
    ).all()

    for event in events:
        if event.locked_by and event.locked_until and event.locked_until > now:
            raise ValueError("Cannot delete while ingestion dispatch is active.")
        event.status = "cancelled"
        event.locked_by = None
        event.locked_until = None

    document.status = "deleting"

    # Remove vectors before deleting the database record.
    delete_document_vectors(str(document_id))

    # The stored filename is not trusted as a filesystem path.
    pdf_path = (UPLOAD_DIR / f"{document_id}.pdf").resolve()
    upload_root = UPLOAD_DIR.resolve()

    if upload_root not in pdf_path.parents:
        raise ValueError("Invalid document storage path.")

    if pdf_path.exists():
        pdf_path.unlink()

    # Preserve submissions and all their claims/verdict history.
    db.execute(
        update(Submission)
        .where(Submission.document_id == document_id)
        .values(document_id=None)
    )

    db.delete(document)
    db.flush()

    return {"document_id": str(document_id), "status": "deleted"}

def _execute_correct_verdict(db, action: PendingAction) -> dict:
    payload = action.payload or {}

    try:
        claim_id = UUID(str(payload.get("claim_id")))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("Stored action has an invalid claim ID.") from None

    try:
        label = VerdictLabel(payload.get("label"))
    except (ValueError, TypeError):
        raise ValueError("Stored action has an invalid verdict label.") from None

    explanation = payload.get("explanation")
    if not isinstance(explanation, str) or not explanation.strip():
        raise ValueError("Stored action has an invalid explanation.")

    claim = db.scalar(
        select(Claim)
        .where(Claim.id == claim_id)
        .with_for_update()
    )
    if claim is None:
        raise ValueError("Claim not found.")

    verdict = Verdict(
        claim_id=claim_id,
        label=label,
        explanation=explanation.strip(),
        confidence=None,
    )
    db.add(verdict)
    db.flush()

    event_id = uuid4()

    db.add(
        KafkaOutboxEvent(
            id=event_id,
            topic="verdict.issued",
            event_key=str(claim_id),
            event_type="verdict.issued",
            aggregate_type="claim",
            aggregate_id=claim_id,
            payload={
                "event_id": str(event_id),
                "claim_id": str(claim_id),
                "verdict_id": str(verdict.id),
                "label": label.value,
                "explanation": explanation.strip(),
                "confidence": None,
            },
        )
    )

    db.add(
        OutboxEvent(
            event_type="verdict.evaluation.requested",
            aggregate_type="verdict",
            aggregate_id=verdict.id,
            payload={"verdict_id": str(verdict.id)},
        )
    )

    return {
        "claim_id": str(claim_id),
        "verdict_id": str(verdict.id),
        "label": label.value,
        "status": "corrected",
        "note": "Manual correction; no new evidence was attached.",
    }

def execute_approved_action(
    action_id: str,
    *,
    session_factory=SessionLocal,
) -> dict:
    """Execute one approved MCP action exactly once at the database level."""

    try:
        normalized_id = UUID(action_id)
    except (ValueError, TypeError, AttributeError):
        raise ValueError("action_id must be a valid UUID.") from None

    with session_factory.begin() as db:
        action = db.scalar(
            select(PendingAction)
            .where(PendingAction.id == normalized_id)
            .with_for_update()
        )

        if action is None:
            raise ValueError("Pending action not found.")

        if action.status != PendingActionStatus.approved:
            raise ValueError("Only approved actions can be executed.")

        if action.execution_status == "succeeded":
            return {
                "action_id": str(action.id),
                "execution_status": "succeeded",
                "message": "Action was already executed.",
            }

        if action.tool_name == "add_document":
            result = _execute_add_document(db, action)
        elif action.tool_name == "delete_document":
            result = _execute_delete_document(db, action)
        elif action.tool_name == "correct_verdict":
            result = _execute_correct_verdict(db, action)
        else:
            raise ValueError(
                f"Execution is not implemented for '{action.tool_name}'."
            )

        action.execution_status = "succeeded"
        action.executed_at = utc_now()
        action.execution_error = None

        response = {
            "action_id": str(action.id),
            "tool_name": action.tool_name,
            "execution_status": "succeeded",
            "result": result,
        }

    return response

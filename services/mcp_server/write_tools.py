"""Approval-gated MCP write tools."""

import base64
import binascii
from pathlib import Path
from uuid import UUID

from services.mcp_server.actions import create_pending_action


MAX_FILE_SIZE = 25 * 1024 * 1024


def add_document(filename: str, content_base64: str) -> dict:
    """Request PDF ingestion. The document is not added until approved."""

    if not isinstance(filename, str) or not filename.strip():
        raise ValueError("filename must not be blank.")

    safe_filename = Path(filename).name
    if not safe_filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are accepted.")

    if not isinstance(content_base64, str) or not content_base64.strip():
        raise ValueError("content_base64 must not be blank.")

    try:
        content = base64.b64decode(content_base64, validate=True)
    except (binascii.Error, ValueError):
        raise ValueError("content_base64 must contain valid base64 data.") from None

    if not content or len(content) > MAX_FILE_SIZE:
        raise ValueError("PDF must be between 1 byte and 25 MB.")

    if not content.startswith(b"%PDF-"):
        raise ValueError("File content is not a valid PDF.")

    return create_pending_action(
        "add_document",
        {
            "filename": safe_filename,
            "content_base64": content_base64,
        },
    )


def delete_document(document_id: str) -> dict:
    """Request document deletion. No document is deleted until approved."""

    try:
        normalized_id = str(UUID(document_id))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("document_id must be a valid UUID.") from None

    return create_pending_action(
        "delete_document",
        {"document_id": normalized_id},
    )


def correct_verdict(
    claim_id: str,
    label: str,
    explanation: str,
) -> dict:
    """Request a verdict correction. No verdict changes until approved."""

    try:
        normalized_id = str(UUID(claim_id))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("claim_id must be a valid UUID.") from None

    allowed_labels = {"supported", "refuted", "not_enough_info"}
    if not isinstance(label, str) or label not in allowed_labels:
        raise ValueError("label must be supported, refuted, or not_enough_info.")

    if not isinstance(explanation, str) or not explanation.strip():
        raise ValueError("explanation must not be blank.")

    if len(explanation) > 5000:
        raise ValueError("explanation must not exceed 5000 characters.")

    return create_pending_action(
        "correct_verdict",
        {
            "claim_id": normalized_id,
            "label": label,
            "explanation": explanation.strip(),
        },
    )

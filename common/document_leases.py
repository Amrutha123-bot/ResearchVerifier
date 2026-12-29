
"""Atomic document-processing claims and lease management."""

import uuid

from sqlalchemy import and_, func, or_, update

from common.models import Document


DEFAULT_LEASE_SECONDS = 300


def claim_document(
    db,
    document_id: uuid.UUID,
    lease_seconds: int = DEFAULT_LEASE_SECONDS,
) -> str | None:
    """Atomically claim an available document.

    Returns the unique owner token if the claim succeeds.
    Returns None if another worker owns the active lease.
    """

    if lease_seconds <= 0:
        raise ValueError("lease_seconds must be positive.")

    owner_token = str(uuid.uuid4())

    statement = (
        update(Document)
        .where(
            Document.id == document_id,
            or_(
                Document.status.in_(("queued", "uploaded", "retrying")),
                and_(
                    Document.status == "indexing",
                    or_(
                        Document.processing_lease_expires_at.is_(None),
                        Document.processing_lease_expires_at < func.clock_timestamp(),
                    ),
                ),
            ),
        )
        .values(
            status="indexing",
            processing_owner=owner_token,
            processing_started_at=func.clock_timestamp(),
            processing_lease_expires_at=(
                func.clock_timestamp() + func.make_interval(0, 0, 0, 0, 0, 0, lease_seconds)
            ),
            processing_attempts=Document.processing_attempts + 1,
        )
        .returning(Document.id)
    )

    claimed_document = db.execute(statement).scalar_one_or_none()

    if claimed_document is None:
        db.rollback()
        return None

    db.commit()
    return owner_token

def renew_document_lease(
    db,
    document_id: uuid.UUID,
    owner_token: str,
    lease_seconds: int = DEFAULT_LEASE_SECONDS,
) -> bool:
    """Extend an active lease owned by this worker."""

    if lease_seconds <= 0:
        raise ValueError("lease_seconds must be positive.")

    statement = (
        update(Document)
        .where(
            Document.id == document_id,
            Document.processing_owner == owner_token,
            Document.processing_lease_expires_at > func.clock_timestamp(),
            Document.status == "indexing",
        )
        .values(
            processing_lease_expires_at=(
                func.clock_timestamp() + func.make_interval(0, 0, 0, 0, 0, 0, lease_seconds)
            )
        )
        .returning(Document.id)
    )

    renewed = db.execute(statement).scalar_one_or_none()

    if renewed is None:
        db.rollback()
        return False

    db.commit()
    return True


def finish_document(
    db,
    document_id: uuid.UUID,
    owner_token: str,
    status: str,
) -> bool:
    """Update document status only while this worker owns an active lease."""

    if status not in ("indexed", "failed", "retrying"):
        raise ValueError("Invalid final document status.")

    statement = (
        update(Document)
        .where(
            Document.id == document_id,
            Document.processing_owner == owner_token,
            Document.processing_lease_expires_at > func.clock_timestamp(),
            Document.status == "indexing",
        )
        .values(
            status=status,
            processing_owner=None,
            processing_started_at=None,
            processing_lease_expires_at=None,
        )
        .returning(Document.id)
    )

    updated = db.execute(statement).scalar_one_or_none()

    if updated is None:
        db.rollback()
        return False

    db.commit()
    return True


import uuid

from common.document_leases import claim_document
from common.models import Document

from common.document_leases import (
    claim_document,
    renew_document_lease,
    finish_document,
)
def test_claim_document_creates_active_lease(db_session):
    document = Document(
        filename="lease-test.pdf",
        mime_type="application/pdf",
        status="uploaded",
    )

    db_session.add(document)
    db_session.commit()

    owner_token = claim_document(
        db_session,
        document.id,
        lease_seconds=300,
    )

    assert owner_token is not None
    assert len(owner_token) == 36

    db_session.refresh(document)

    assert document.status == "indexing"
    assert document.processing_owner == owner_token
    assert document.processing_started_at is not None
    assert document.processing_lease_expires_at is not None
    assert document.processing_attempts == 1

def test_renew_document_lease(db_session):
    document = Document(
        filename="renew-test.pdf",
        mime_type="application/pdf",
        status="uploaded",
    )
    db_session.add(document)
    db_session.commit()

    owner_token = claim_document(db_session, document.id)

    assert owner_token is not None

    renewed = renew_document_lease(
        db_session,
        document.id,
        owner_token,
        lease_seconds=600,
    )

    assert renewed is True


def test_wrong_owner_cannot_finish_document(db_session):
    document = Document(
        filename="owner-test.pdf",
        mime_type="application/pdf",
        status="uploaded",
    )
    db_session.add(document)
    db_session.commit()

    owner_token = claim_document(db_session, document.id)

    assert owner_token is not None

    finished = finish_document(
        db_session,
        document.id,
        "wrong-owner-token",
        "indexed",
    )

    assert finished is False

    db_session.refresh(document)
    assert document.status == "indexing"
    assert document.processing_owner == owner_token

def test_owner_can_finish_document(db_session):
    document = Document(
        filename="finish-test.pdf",
        mime_type="application/pdf",
        status="uploaded",
    )
    db_session.add(document)
    db_session.commit()

    owner_token = claim_document(db_session, document.id)

    assert owner_token is not None

    finished = finish_document(
        db_session,
        document.id,
        owner_token,
        "indexed",
    )

    assert finished is True

    db_session.refresh(document)

    assert document.status == "indexed"
    assert document.processing_owner is None
    assert document.processing_started_at is None
    assert document.processing_lease_expires_at is None



def test_expired_lease_can_be_reclaimed_after_worker_crash(db_session):
    import time

    document = Document(
        filename="crash-recovery-test.pdf",
        mime_type="application/pdf",
        status="uploaded",
    )

    db_session.add(document)
    db_session.commit()

    # Worker A claims the document.
    first_owner = claim_document(
        db_session,
        document.id,
        lease_seconds=1,
    )

    assert first_owner is not None

    # Simulate Worker A crashing without completing the job.
    time.sleep(2)

    # Worker B should reclaim the expired lease.
    second_owner = claim_document(
        db_session,
        document.id,
        lease_seconds=300,
    )

    assert second_owner is not None
    assert second_owner != first_owner

    db_session.refresh(document)

    assert document.status == "indexing"
    assert document.processing_owner == second_owner
    assert document.processing_attempts == 2

    # Worker A must no longer be able to finish the document.
    old_worker_finished = finish_document(
        db_session,
        document.id,
        first_owner,
        "indexed",
    )

    assert old_worker_finished is False

    # Worker B still owns the active lease.
    db_session.refresh(document)
    assert document.processing_owner == second_owner
def test_claim_queued_document_creates_active_lease(db_session):
    document = Document(
        filename="queued-lease-test.pdf",
        mime_type="application/pdf",
        status="queued",
    )
    db_session.add(document)
    db_session.commit()

    owner_token = claim_document(db_session, document.id)

    assert owner_token is not None

    db_session.refresh(document)
    assert document.status == "indexing"
    assert document.processing_owner == owner_token
    assert document.processing_attempts == 1


from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from common.database import get_db
from common.models import Claim, Submission, ClaimStatus, Verdict, Evidence
from common.schemas import ClaimEdit, ClaimRead, ClaimDetailRead, VerdictRead, EvidenceRead
from uuid import UUID


router = APIRouter(prefix="/claims", tags=["claims"])


@router.patch(
    "/{claim_id}",
    response_model=ClaimRead,
    status_code=status.HTTP_200_OK,
)
def edit_claim(
    claim_id: UUID,
    claim_edit: ClaimEdit,
    db: Session = Depends(get_db),
):
    """PATCH /{claim_id}

    Edit a claim's text or status.
    Only draft and excluded claims may be edited or restored.
    PATCH may update text and change status to draft or excluded only.
    Approval belongs exclusively to POST /submissions/{submission_id}/verify.

    Apply non-null text and status fields independently.
    Explicit null fields must not overwrite existing values.

    Acquires the parent submission row lock to prevent concurrent
    approval and editing conflicts, consistent with manual creation
    and approval endpoints.
    """
    # Query submission_id from the claim first
    submission_id = db.query(Claim.submission_id).filter(
        Claim.id == claim_id
    ).scalar()

    if submission_id is None:
        raise HTTPException(status_code=404, detail="Claim not found")

    # Acquire the parent submission row lock to prevent concurrent
    # approval and editing conflicts
    submission = db.query(Submission).filter(
        Submission.id == submission_id
    ).with_for_update().first()

    if submission is None:
        raise HTTPException(status_code=404, detail="Submission not found")

    # Look up the claim with populate_existing to read current state
    claim = db.get(Claim, claim_id, populate_existing=True)

    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found")

    # Only draft and excluded claims may be edited or restored
    if claim.status not in [ClaimStatus.draft, ClaimStatus.excluded]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot edit claim with status {claim.status}. "
                   f"Only draft and excluded claims may be edited.",
        )

    # Apply non-null text field independently; explicit null does not overwrite
    if claim_edit.text is not None:
        if claim_edit.text == "":
            raise HTTPException(
                status_code=400,
                detail="text must not be blank",
            )
        claim.text = claim_edit.text

    # Assign status using ClaimStatus enum, applied independently
    if claim_edit.status is not None:
        claim.status = ClaimStatus(claim_edit.status)

    # Flush changes to synchronize state, construct response and commit within
    # a single transaction block so any failure triggers rollback
    try:
        db.flush()

        response = ClaimRead.model_validate(claim, from_attributes=True)

        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to update claim. Database error, changes rolled back.",
        )

    return response


@router.get(
    "/{claim_id}",
    response_model=ClaimDetailRead,
    status_code=status.HTTP_200_OK,
)
def get_claim(
    claim_id: UUID,
    db: Session = Depends(get_db),
):
    """GET /{claim_id}

    Retrieve a claim by ID with its latest verdict and associated evidence.
    Returns 404 if the claim does not exist.
    """
    # Look up the claim with populate_existing to read current state
    claim = db.get(Claim, claim_id, populate_existing=True)

    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found")

    # Query the latest verdict for this claim
    # (Verdict has a claim_id foreign key; order by creation date to get latest)
    verdict = db.query(Verdict).filter(
        Verdict.claim_id == claim_id
    ).order_by(Verdict.created_at.desc()).first()

    # Query associated evidence for this claim through the latest verdict
    # Evidence has a verdict_id foreign key linking to Verdict
    if verdict is not None:
        evidence = db.query(Evidence).filter(
            Evidence.verdict_id == verdict.id
        ).all()
    else:
        evidence = []

    # Build verdict read if a verdict exists
    verdict_read = None
    if verdict is not None:
        verdict_read = VerdictRead(
            id=verdict.id,
            claim_id=verdict.claim_id,
            label=verdict.label,
            explanation=verdict.explanation,
            contradiction_flag=verdict.contradiction_flag,
            contradiction_reason=verdict.contradiction_reason,
            created_at=verdict.created_at,
        )

    # Build evidence reads
    evidence_reads = [
        EvidenceRead(
            id=ev.id,
            verdict_id=ev.verdict_id,
            source_type=ev.source_type,
            content_type=ev.content_type,
            classification=ev.classification,
            title=ev.title,
            source_url=ev.source_url,
            source_ref=ev.source_ref,
            snippet=ev.snippet,
            publication_date=ev.publication_date,
            citation_count=ev.citation_count,
            relevance_score=ev.relevance_score,
            retrieved_at=ev.retrieved_at,
        )
        for ev in evidence
    ]

    # Build and return ClaimDetailRead response
    claim_read = ClaimRead.model_validate(claim, from_attributes=True)

    return ClaimDetailRead(
        id=claim_read.id,
        submission_id=claim_read.submission_id,
        text=claim_read.text,
        status=claim_read.status,
        created_at=claim_read.created_at,
        updated_at=claim_read.updated_at,
        verdict=verdict_read,
        evidence=evidence_reads,
    )

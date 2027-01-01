from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.orm import Session
from sqlalchemy import func

from common.database import get_db
from common.models import Submission, Claim, Document, ClaimStatus, InputType, SubmissionStatus, KafkaOutboxEvent
from common.schemas import (
    ClaimCreate,
    ClaimCreatedResponse,
    ClaimRead,
    ClaimVerify,
    SubmissionCreate,
    SubmissionRead,
    SubmissionDetailRead,
)
from common.config import MAX_CLAIMS_PER_SUBMISSION, ENABLE_KAFKA
from uuid import UUID, uuid4


router = APIRouter(prefix="/submissions", tags=["submissions"])


@router.post(
    "/{submission_id}/claims",
    response_model=ClaimCreatedResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_claims(
    submission_id: UUID,
    claim_create: ClaimCreate,
    db: Session = Depends(get_db),
):
    """POST /submissions/{submission_id}/claims

    Manual draft-claim entry for text submissions awaiting review.
    Validates submission existence, nonblank claim text,
    10000-character limit, and maximum five claims per submission total.
    Never generates fake claims - only accepts user-provided text.
    Does not imply that extraction or verification jobs have been queued.

    Enforces cumulative five-claim limit using submission row lock
    to prevent concurrent requests bypassing the limit.
    """
    # Lock the submission row for update to prevent concurrent bypass
    submission = db.query(Submission).filter(
        Submission.id == submission_id
    ).with_for_update().first()

    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Submission {submission_id} not found",
        )

    # Allow manual claim entry only for text submissions in review_required status
    # Do not overwrite existing submission states
    if submission.input_type != InputType.text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Manual claim entry is only allowed for text submissions",
        )

    if submission.status != SubmissionStatus.review_required:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Manual claim entry is only allowed for submissions with review_required status, got {submission.status}",
        )

    # Count existing claims for this submission to enforce cumulative limit
    existing_claims_count = db.query(func.count(Claim.id)).filter(
        Claim.submission_id == submission_id
    ).scalar() or 0

    # Enforce maximum of five TOTAL claims per submission, including existing claims
    # Read from configuration, capped at the approved maximum of five
    max_claims = min(MAX_CLAIMS_PER_SUBMISSION, 5)
    new_claims_count = len(claim_create.texts)
    total_claims_after = existing_claims_count + new_claims_count

    if total_claims_after > max_claims:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot add {new_claims_count} claims. Maximum {max_claims} claims allowed per submission. "
                   f"Existing claims: {existing_claims_count}, "
                   f"Total would be {total_claims_after}.",
        )

    # Validate all claim texts before inserting any records
    # (Schema validation already ensures non-empty, non-blank, within 10000 chars)
    # Double-check here for robustness at the database boundary
    for text in claim_create.texts:
        if not text or not text.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Claim text must not be empty or blank",
            )
        if len(text) > 10000:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Claim text exceeds 10000 character limit",
            )

    # Insert all new claims, flush, build response and commit within
    # a single transaction block so any failure triggers rollback
    created_claims: list[Claim] = []
    try:
        for text in claim_create.texts:
            claim = Claim(
                submission_id=submission_id,
                text=text,
                status=ClaimStatus.draft,
            )
            db.add(claim)
            created_claims.append(claim)

        db.flush()  # Generate IDs and timestamps for all new claims once

        # Build response from newly created claims only (not all existing claims)
        claim_reads = [
            ClaimRead(
                id=claim.id,
                submission_id=claim.submission_id,
                text=claim.text,
                status=claim.status,
                created_at=claim.created_at,
                updated_at=claim.updated_at,
            )
            for claim in created_claims
        ]

        total_claims = existing_claims_count + len(created_claims)

        response = ClaimCreatedResponse(
            submission_id=submission_id,
            status=submission.status,
            claims=claim_reads,
            total_claims=total_claims,
        )

        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create claims. Database error, changes rolled back.",
        )

    return response


@router.post(
    "",
    response_model=SubmissionRead,
    status_code=status.HTTP_201_CREATED,
)
def create_submission(
    submission_create: SubmissionCreate,
    db: Session = Depends(get_db),
):
    """Create a text submission awaiting manual claim review."""

    if submission_create.selected_sources == []:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="selected_sources must not be empty",
        )

    if submission_create.input_type == InputType.pdf:
        document = db.get(Document, submission_create.document_id)

        if document is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found",
            )

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="PDF submission processing is not supported until Day 4",
        )

    selected_sources = (
        [source.value for source in submission_create.selected_sources]
        if submission_create.selected_sources is not None
        else None
    )

    try:
        submission = Submission(
            input_type=submission_create.input_type,
            input_text=submission_create.input_text,
            document_id=submission_create.document_id,
            selected_sources=selected_sources,
            status=SubmissionStatus.review_required,
        )

        db.add(submission)
        db.flush()

        response = SubmissionRead.model_validate(
            submission,
            from_attributes=True,
        )

        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create submission",
        )

    return response


@router.get(
    "/{submission_id}",
    response_model=SubmissionDetailRead,
    status_code=status.HTTP_200_OK,
)
def get_submission(
    submission_id: UUID,
    db: Session = Depends(get_db),
):
    """GET /submissions/{submission_id}

    Retrieve a submission by ID with its nested claims and details.
    Returns 404 if the submission does not exist.
    """
    submission = db.query(Submission).filter(
        Submission.id == submission_id
    ).first()

    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Submission {submission_id} not found",
        )

    # Query all claims for this submission
    claims = db.query(Claim).filter(
        Claim.submission_id == submission_id
    ).all()

    # Build ClaimRead objects for the response
    claim_reads = [
        ClaimRead(
            id=claim.id,
            submission_id=claim.submission_id,
            text=claim.text,
            status=claim.status,
            created_at=claim.created_at,
            updated_at=claim.updated_at,
        )
        for claim in claims
    ]

    # Build and return SubmissionDetailRead response
    submission_read = SubmissionDetailRead(
        id=submission.id,
        input_type=submission.input_type.value if hasattr(submission.input_type, 'value') else submission.input_type,
        input_text=submission.input_text,
        document_id=submission.document_id,
        status=submission.status.value if hasattr(submission.status, 'value') else submission.status,
        selected_sources=submission.selected_sources,
        created_at=submission.created_at,
        updated_at=submission.updated_at,
        claims=claim_reads,
    )

    return submission_read



@router.post(
    "/{submission_id}/verify",
    status_code=status.HTTP_200_OK,
)
def verify_claims(
    submission_id: UUID,
    request: ClaimVerify,
    db: Session = Depends(get_db),
):
    """Atomically approve claims without duplicate mutations."""

    if not ENABLE_KAFKA:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Claim verification is temporarily unavailable because Kafka processing is disabled.",
        )

    try:
        submission = db.query(Submission).filter(
            Submission.id == submission_id
        ).with_for_update().first()

        if submission is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Submission not found",
            )

        if submission.status != SubmissionStatus.review_required:
            if submission.status == SubmissionStatus.verifying:
                existing_claims = db.query(Claim).filter(
                    Claim.id.in_(request.claim_ids),
                    Claim.submission_id == submission_id,
                ).all()
                existing_by_id = {
                    claim.id: claim for claim in existing_claims
                }

                if all(
                    claim_id in existing_by_id
                    and existing_by_id[claim_id].status == ClaimStatus.approved
                    for claim_id in request.claim_ids
                ):
                    return {
                        "submission_id": str(submission_id),
                        "approved_claims": [
                            str(claim_id) for claim_id in request.claim_ids
                        ],
                        "message": f"{len(request.claim_ids)} claims approved",
                    }

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Submission must be awaiting review",
            )

        claims = db.query(Claim).filter(
            Claim.id.in_(request.claim_ids),
            Claim.submission_id == submission_id,
        ).all()

        claims_by_id = {
            claim.id: claim for claim in claims
        }

        # Validate every claim before changing anything.
        for claim_id in request.claim_ids:
            claim = claims_by_id.get(claim_id)

            if claim is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Claim does not belong to this submission",
                )

            if claim.status not in (
                ClaimStatus.draft,
                ClaimStatus.approved,
            ):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Only draft or approved claims are allowed",
                )

        # Approve draft claims and create events only for new transitions.
        newly_approved_claims = []

        for claim in claims:
            if claim.status == ClaimStatus.draft:
                claim.status = ClaimStatus.approved
                newly_approved_claims.append(claim)

        for claim in newly_approved_claims:
            event_id = uuid4()

            db.add(
                KafkaOutboxEvent(
                    id=event_id,
                    topic="claim.submitted",
                    event_key=str(claim.id),
                    event_type="claim.submitted",
                    aggregate_type="claim",
                    aggregate_id=claim.id,
                    payload={
                        "event_id": str(event_id),
                        "claim_id": str(claim.id),
                        "submission_id": str(submission_id),
                        "claim_text": claim.text,
                        "selected_sources": list(
                            submission.selected_sources or []
                        ),
                    },
                )
            )

        submission.status = SubmissionStatus.verifying
        db.flush()

        response = {
            "submission_id": str(submission_id),
            "approved_claims": [
                str(claim_id)
                for claim_id in request.claim_ids
            ],
            "message": (
                f"{len(request.claim_ids)} claims approved"
            ),
        }

        db.commit()
        return response

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Claim approval failed. Changes rolled back.",
        )

from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from common.database import get_db
from common.models import Feedback, Verdict, KafkaOutboxEvent
from common.schemas import FeedbackCreate, FeedbackRead


router = APIRouter(prefix="/verdicts", tags=["feedback"])


@router.post(
    "/{verdict_id}/feedback",
    response_model=FeedbackRead,
    status_code=status.HTTP_201_CREATED,
)
def create_feedback(
    verdict_id: UUID,
    feedback_data: FeedbackCreate,
    db: Session = Depends(get_db),
):
    verdict = db.scalar(
        select(Verdict).where(Verdict.id == verdict_id)
    )

    if verdict is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Verdict not found",
        )

    feedback_id = uuid4()
    event_id = uuid4()

    feedback = Feedback(
        id=feedback_id,
        verdict_id=verdict_id,
        rating=feedback_data.rating,
        comment=feedback_data.comment,
    )

    event = KafkaOutboxEvent(
        id=event_id,
        topic="feedback.given",
        event_key=str(feedback_id),
        event_type="feedback.given",
        aggregate_type="feedback",
        aggregate_id=feedback_id,
        payload={
            "event_id": str(event_id),
            "feedback_id": str(feedback_id),
            "verdict_id": str(verdict_id),
            "rating": feedback_data.rating,
            "comment": feedback_data.comment,
        },
    )

    db.add(feedback)
    db.add(event)
    db.commit()
    db.refresh(feedback)

    return feedback

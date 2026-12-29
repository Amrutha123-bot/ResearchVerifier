"""Human approval and rejection for MCP action requests."""

import getpass
from uuid import UUID

from sqlalchemy import select

from common.database import SessionLocal
from common.models import PendingAction, PendingActionStatus


def decide_action(
    action_id: str,
    decision: str,
    *,
    session_factory=SessionLocal,
) -> dict:
    """Record one operator decision for a pending MCP action."""

    try:
        normalized_id = UUID(action_id)
    except (ValueError, TypeError, AttributeError):
        raise ValueError("action_id must be a valid UUID.") from None

    if decision not in {"approve", "reject"}:
        raise ValueError("decision must be 'approve' or 'reject'.")

    new_status = (
        PendingActionStatus.approved
        if decision == "approve"
        else PendingActionStatus.rejected
    )

    with session_factory.begin() as db:
        action = db.scalar(
            select(PendingAction)
            .where(PendingAction.id == normalized_id)
            .with_for_update()
        )

        if action is None:
            raise ValueError("Pending action not found.")

        if action.status != PendingActionStatus.pending:
            raise ValueError("Action has already been decided.")

        action.status = new_status
        action.decided_by = getpass.getuser()
        action.decided_at = __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc
        )

        result = {
            "action_id": str(action.id),
            "tool_name": action.tool_name,
            "status": new_status.value,
            "decided_by": action.decided_by,
            "message": "Decision recorded. Approved actions have not yet been executed."
            if decision == "approve"
            else "Action rejected. No project data was changed.",
        }

    return result

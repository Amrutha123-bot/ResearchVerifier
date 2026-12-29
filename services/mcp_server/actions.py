"""Shared approval-gated action requests for the MCP server."""

import getpass
from uuid import uuid4

from common.database import SessionLocal
from common.models import PendingAction, PendingActionStatus


ALLOWED_ACTIONS = {
    "add_document",
    "delete_document",
    "correct_verdict",
}


def create_pending_action(
    tool_name: str,
    payload: dict,
    *,
    session_factory=SessionLocal,
) -> dict:
    """Record a write request without executing the requested mutation."""

    if tool_name not in ALLOWED_ACTIONS:
        raise ValueError("Unsupported action.")

    if not isinstance(payload, dict) or not payload:
        raise ValueError("Action payload must be a non-empty object.")

    action_id = uuid4()
    requested_by = getpass.getuser()

    with session_factory.begin() as db:
        action = PendingAction(
            id=action_id,
            tool_name=tool_name,
            payload=payload,
            status=PendingActionStatus.pending,
            requested_by=requested_by,
        )
        db.add(action)
        db.flush()

    return {
        "action_id": str(action_id),
        "tool_name": tool_name,
        "status": PendingActionStatus.pending.value,
        "message": "Action submitted for human approval. No project data was changed.",
    }

from uuid import uuid4

import pytest
from sqlalchemy.orm import sessionmaker

from common.models import PendingAction, PendingActionStatus
from services.mcp_server.approval import decide_action


def make_session_factory(db_session):
    return sessionmaker(
        bind=db_session.connection(),
        join_transaction_mode="create_savepoint",
    )


def test_approve_pending_action(db_session, monkeypatch):
    monkeypatch.setattr(
        "services.mcp_server.approval.getpass.getuser",
        lambda: "test-operator",
    )
    action = PendingAction(
        tool_name="delete_document",
        payload={"document_id": str(uuid4())},
        requested_by="mcp-client",
    )
    db_session.add(action)
    db_session.commit()

    result = decide_action(
        str(action.id),
        "approve",
        session_factory=make_session_factory(db_session),
    )

    db_session.refresh(action)
    assert result["status"] == "approved"
    assert action.status == PendingActionStatus.approved
    assert action.decided_by == "test-operator"
    assert action.decided_at is not None


def test_reject_pending_action(db_session):
    action = PendingAction(
        tool_name="correct_verdict",
        payload={"claim_id": str(uuid4())},
        requested_by="mcp-client",
    )
    db_session.add(action)
    db_session.commit()

    result = decide_action(
        str(action.id),
        "reject",
        session_factory=make_session_factory(db_session),
    )

    db_session.refresh(action)
    assert result["status"] == "rejected"
    assert action.status == PendingActionStatus.rejected
    assert action.decided_at is not None


def test_cannot_decide_action_twice(db_session):
    action = PendingAction(
        tool_name="delete_document",
        payload={"document_id": str(uuid4())},
        requested_by="mcp-client",
    )
    db_session.add(action)
    db_session.commit()

    factory = make_session_factory(db_session)
    decide_action(str(action.id), "approve", session_factory=factory)

    with pytest.raises(ValueError, match="already been decided"):
        decide_action(str(action.id), "reject", session_factory=factory)


def test_invalid_action_id_is_rejected():
    with pytest.raises(ValueError, match="valid UUID"):
        decide_action("not-a-uuid", "approve")


def test_invalid_decision_is_rejected():
    with pytest.raises(ValueError, match="decision must be"):
        decide_action(str(uuid4()), "maybe")


"""Integration tests for the Research Verifier gateway."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

import pytest
from sqlalchemy import func

from common.models import (
    Submission,
    Document,
    Claim,
    ClaimStatus,
    SubmissionStatus,
    Verdict,
    VerdictLabel,
    Evidence,
    EvidenceClassification,
    SourceType,
    ContentType,
    OutboxEvent,
    KafkaOutboxEvent,
    Feedback,
)


def create_submission(client, **kwargs):
    payload = {
        "input_type": "text",
        "input_text": "Example research claim",
    }
    payload.update(kwargs)

    response = client.post("/submissions", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def create_claims(client, submission_id, texts):
    response = client.post(
        f"/submissions/{submission_id}/claims",
        json={"texts": texts},
    )
    assert response.status_code == 201, response.text
    return response.json()


def get_claim_from_db(db_session, claim_id):
    return db_session.get(
        Claim,
        UUID(claim_id),
        populate_existing=True,
    )


# --------------------------------------------------
# 1. Submission creation
# --------------------------------------------------

def test_create_text_submission(client, db_session):
    data = create_submission(client)

    assert data["input_type"] == "text"
    assert data["input_text"] == "Example research claim"
    assert data["status"] == "review_required"

    saved = db_session.get(
        Submission, UUID(data["id"])
    )
    assert saved is not None
    assert saved.input_text == data["input_text"]


def test_missing_pdf_document(client):
    response = client.post(
        "/submissions",
        json={
            "input_type": "pdf",
            "document_id": str(uuid4()),
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found"


def test_existing_pdf_document(client, db_session):
    document = Document(
        filename="test.pdf",
        mime_type="application/pdf",
        pages=1,
    )
    db_session.add(document)
    db_session.flush()

    response = client.post(
        "/submissions",
        json={
            "input_type": "pdf",
            "document_id": str(document.id),
        },
    )

    assert response.status_code == 400
    assert "Day 4" in response.json()["detail"]


@pytest.mark.parametrize(
    "payload",
    [
        {"input_type": "invalid"},
        {"input_type": "text"},
        {"input_type": "text", "input_text": "   "},
        {"input_type": "text", "input_text": 123},
        {"input_type": "pdf"},
        {
            "input_type": "text",
            "input_text": "Test",
            "document_id": str(uuid4()),
        },
        {
            "input_type": "pdf",
            "document_id": str(uuid4()),
            "input_text": "Not allowed",
        },
        {
            "input_type": "text",
            "input_text": "Test",
            "selected_sources": ["invalid"],
        },
    ],
)
def test_invalid_submission_schema(client, payload):
    response = client.post("/submissions", json=payload)
    assert response.status_code == 422


def test_default_sources(client, db_session):
    data = create_submission(client)
    assert data["selected_sources"] is None

    saved = db_session.get(
        Submission, UUID(data["id"])
    )
    assert saved.selected_sources is None


def test_empty_sources_rejected(client, db_session):
    before = db_session.query(
        func.count(Submission.id)
    ).scalar()

    response = client.post(
        "/submissions",
        json={
            "input_type": "text",
            "input_text": "Test",
            "selected_sources": [],
        },
    )

    assert response.status_code == 400

    after = db_session.query(
        func.count(Submission.id)
    ).scalar()

    assert after == before


def test_selected_sources_persisted(client, db_session):
    sources = ["document", "web", "academic"]

    data = create_submission(
        client, selected_sources=sources
    )

    assert data["selected_sources"] == sources

    saved = db_session.get(
        Submission, UUID(data["id"])
    )
    assert saved.selected_sources == sources


# --------------------------------------------------
# 2. Manual claim creation
# --------------------------------------------------

def test_create_manual_claims(client, db_session):
    submission = create_submission(client)
    sid = submission["id"]

    result = create_claims(
        client, sid, ["First claim", "Second claim"]
    )

    assert result["submission_id"] == sid
    assert result["total_claims"] == 2
    assert len(result["claims"]) == 2

    for claim in result["claims"]:
        assert claim["status"] == "draft"

        saved = get_claim_from_db(
            db_session, claim["id"]
        )
        assert saved is not None
        assert saved.text == claim["text"]
        assert saved.submission_id == UUID(sid)


def test_cumulative_claim_limit(
    client, db_session, monkeypatch
):
    monkeypatch.setattr(
        "services.gateway.routers.submissions."
        "MAX_CLAIMS_PER_SUBMISSION",
        5,
    )

    sid = create_submission(client)["id"]

    first = create_claims(
        client, sid, ["One", "Two", "Three"]
    )
    assert first["total_claims"] == 3

    second = create_claims(
        client, sid, ["Four", "Five"]
    )
    assert second["total_claims"] == 5
    assert len(second["claims"]) == 2

    response = client.post(
        f"/submissions/{sid}/claims",
        json={"texts": ["Six"]},
    )

    assert response.status_code == 400

    count = db_session.query(
        func.count(Claim.id)
    ).filter(
        Claim.submission_id == UUID(sid)
    ).scalar()

    assert count == 5


def test_missing_submission_claim_creation(client):
    response = client.post(
        f"/submissions/{uuid4()}/claims",
        json={"texts": ["Test claim"]},
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "texts",
    [
        [],
        ["   "],
        [123],
        ["x" * 10001],
        ["1", "2", "3", "4", "5", "6"],
    ],
)
def test_invalid_claim_creation(client, texts):
    sid = create_submission(client)["id"]

    response = client.post(
        f"/submissions/{sid}/claims",
        json={"texts": texts},
    )

    assert response.status_code == 422


# --------------------------------------------------
# 3. Claim editing
# --------------------------------------------------

def test_edit_claim_text(client, db_session):
    sid = create_submission(client)["id"]
    result = create_claims(client, sid, ["Original"])
    cid = result["claims"][0]["id"]

    response = client.patch(
        f"/claims/{cid}",
        json={"text": "Updated claim"},
    )

    assert response.status_code == 200
    assert response.json()["text"] == "Updated claim"

    saved = get_claim_from_db(db_session, cid)
    assert saved.text == "Updated claim"


def test_exclude_and_restore_claim(client, db_session):
    sid = create_submission(client)["id"]
    result = create_claims(client, sid, ["Test claim"])
    cid = result["claims"][0]["id"]

    excluded = client.patch(
        f"/claims/{cid}",
        json={"status": "excluded"},
    )

    assert excluded.status_code == 200
    assert excluded.json()["status"] == "excluded"
    assert get_claim_from_db(
        db_session, cid
    ).status == ClaimStatus.excluded

    restored = client.patch(
        f"/claims/{cid}",
        json={"status": "draft"},
    )

    assert restored.status_code == 200
    assert restored.json()["status"] == "draft"
    assert get_claim_from_db(
        db_session, cid
    ).status == ClaimStatus.draft


def test_null_fields_preserve_existing_values(client):
    sid = create_submission(client)["id"]
    cid = create_claims(
        client, sid, ["Original"]
    )["claims"][0]["id"]

    response = client.patch(
        f"/claims/{cid}",
        json={"text": None, "status": "excluded"},
    )

    assert response.status_code == 200
    assert response.json()["text"] == "Original"

    response = client.patch(
        f"/claims/{cid}",
        json={"text": "Updated", "status": None},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "excluded"


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"text": "   "},
        {"status": "approved"},
        {"status": "invalid"},
    ],
)
def test_invalid_claim_edit(client, payload):
    sid = create_submission(client)["id"]
    cid = create_claims(
        client, sid, ["Original"]
    )["claims"][0]["id"]

    response = client.patch(
        f"/claims/{cid}",
        json=payload,
    )

    assert response.status_code == 422


def test_approved_claim_cannot_be_edited(
    client, db_session
):
    sid = create_submission(client)["id"]
    cid = create_claims(
        client, sid, ["Original"]
    )["claims"][0]["id"]

    approval = client.post(
        f"/submissions/{sid}/verify",
        json={"claim_ids": [cid]},
    )
    assert approval.status_code == 200

    response = client.patch(
        f"/claims/{cid}",
        json={"text": "Forbidden change"},
    )

    assert response.status_code == 400

    saved = get_claim_from_db(db_session, cid)
    assert saved.text == "Original"
    assert saved.status == ClaimStatus.approved


def test_missing_claim_edit(client):
    response = client.patch(
        f"/claims/{uuid4()}",
        json={"text": "Updated"},
    )
    assert response.status_code == 404


# --------------------------------------------------
# 4. Submission and claim retrieval
# --------------------------------------------------

def test_nested_submission_retrieval(client):
    sid = create_submission(client)["id"]

    created = create_claims(
        client, sid, ["Claim A", "Claim B"]
    )

    response = client.get(f"/submissions/{sid}")
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == sid

    assert {
        claim["id"] for claim in data["claims"]
    } == {
        claim["id"] for claim in created["claims"]
    }

    assert {
        claim["text"] for claim in data["claims"]
    } == {"Claim A", "Claim B"}


def test_missing_submission(client):
    response = client.get(f"/submissions/{uuid4()}")
    assert response.status_code == 404


def test_missing_claim(client):
    response = client.get(f"/claims/{uuid4()}")
    assert response.status_code == 404


def test_claim_without_verdict(client):
    sid = create_submission(client)["id"]
    cid = create_claims(
        client, sid, ["Test claim"]
    )["claims"][0]["id"]

    response = client.get(f"/claims/{cid}")
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == cid
    assert data["verdict"] is None
    assert data["evidence"] == []


def test_latest_verdict_and_evidence(client, db_session):
    sid = create_submission(client)["id"]
    cid = create_claims(
        client, sid, ["Test claim"]
    )["claims"][0]["id"]

    old_verdict = Verdict(
        claim_id=UUID(cid),
        label=VerdictLabel.not_enough_info,
        explanation="Old test verdict",
        created_at=datetime(
            2025, 1, 1, tzinfo=timezone.utc
        ),
    )

    latest_verdict = Verdict(
        claim_id=UUID(cid),
        label=VerdictLabel.supported,
        explanation="Latest test verdict",
        created_at=datetime(
            2025, 1, 2, tzinfo=timezone.utc
        ),
    )

    db_session.add_all([old_verdict, latest_verdict])
    db_session.flush()

    old_evidence = Evidence(
        verdict_id=old_verdict.id,
        source_type=SourceType.document,
        content_type=ContentType.full_text,
        classification=EvidenceClassification.neutral,
        snippet="Old synthetic test evidence",
    )

    latest_evidence = Evidence(
        verdict_id=latest_verdict.id,
        source_type=SourceType.document,
        content_type=ContentType.full_text,
        classification=EvidenceClassification.supports,
        title="Synthetic test document",
        snippet="Latest synthetic test evidence",
    )

    db_session.add_all([old_evidence, latest_evidence])
    db_session.flush()

    response = client.get(f"/claims/{cid}")
    assert response.status_code == 200

    data = response.json()

    assert data["id"] == cid
    assert data["verdict"]["id"] == str(latest_verdict.id)
    assert data["verdict"]["label"] == "supported"

    assert len(data["evidence"]) == 1
    assert data["evidence"][0]["id"] == str(
        latest_evidence.id
    )
    assert data["evidence"][0]["verdict_id"] == str(
        latest_verdict.id
    )


# --------------------------------------------------
# 5. Atomic approval and idempotency
# --------------------------------------------------

def test_atomic_approval(client, db_session):
    sid = create_submission(client)["id"]

    created = create_claims(
        client, sid, ["First", "Second"]
    )

    ids = [claim["id"] for claim in created["claims"]]

    response = client.post(
        f"/submissions/{sid}/verify",
        json={"claim_ids": ids},
    )

    assert response.status_code == 200
    assert set(response.json()["approved_claims"]) == set(ids)

    saved_submission = db_session.query(Submission).filter(
        Submission.id == sid
    ).one()
    assert saved_submission.status == SubmissionStatus.verifying

    for cid in ids:
        saved = get_claim_from_db(db_session, cid)
        assert saved.status == ClaimStatus.approved


def test_mixed_valid_invalid_approval(
    client, db_session
):
    sid = create_submission(client)["id"]
    cid = create_claims(
        client, sid, ["Valid claim"]
    )["claims"][0]["id"]

    response = client.post(
        f"/submissions/{sid}/verify",
        json={"claim_ids": [cid, str(uuid4())]},
    )

    assert response.status_code == 400
    assert get_claim_from_db(
        db_session, cid
    ).status == ClaimStatus.draft

    event_count = db_session.query(
        func.count(KafkaOutboxEvent.id)
    ).filter(
        KafkaOutboxEvent.aggregate_id == UUID(cid)
    ).scalar()

    assert event_count == 0


def test_cross_submission_rejection(
    client, db_session
):
    sid1 = create_submission(client)["id"]
    sid2 = create_submission(client)["id"]

    cid1 = create_claims(
        client, sid1, ["Local claim"]
    )["claims"][0]["id"]

    cid2 = create_claims(
        client, sid2, ["Foreign claim"]
    )["claims"][0]["id"]

    response = client.post(
        f"/submissions/{sid1}/verify",
        json={"claim_ids": [cid1, cid2]},
    )

    assert response.status_code == 400

    for cid in [cid1, cid2]:
        assert get_claim_from_db(
            db_session, cid
        ).status == ClaimStatus.draft


def test_excluded_claim_approval_rejected(
    client, db_session
):
    sid = create_submission(client)["id"]

    created = create_claims(
        client, sid, ["Draft", "Excluded"]
    )

    cid1, cid2 = [
        claim["id"] for claim in created["claims"]
    ]

    response = client.patch(
        f"/claims/{cid2}",
        json={"status": "excluded"},
    )
    assert response.status_code == 200

    response = client.post(
        f"/submissions/{sid}/verify",
        json={"claim_ids": [cid1, cid2]},
    )

    assert response.status_code == 400

    assert get_claim_from_db(
        db_session, cid1
    ).status == ClaimStatus.draft

    assert get_claim_from_db(
        db_session, cid2
    ).status == ClaimStatus.excluded


def test_repeated_approval_idempotency(
    client, db_session
):
    sid = create_submission(client)["id"]
    cid = create_claims(
        client, sid, ["Test claim"]
    )["claims"][0]["id"]

    payload = {"claim_ids": [cid]}
    endpoint = f"/submissions/{sid}/verify"

    first = client.post(endpoint, json=payload)
    assert first.status_code == 200

    saved = get_claim_from_db(db_session, cid)
    assert saved.status == ClaimStatus.approved
    first_updated_at = saved.updated_at

    events = db_session.query(KafkaOutboxEvent).filter(
        KafkaOutboxEvent.aggregate_id == UUID(cid)
    ).all()

    assert len(events) == 1
    assert events[0].topic == "claim.submitted"
    assert events[0].event_type == "claim.submitted"
    assert events[0].event_key == cid
    assert events[0].payload["claim_id"] == cid
    assert events[0].payload["submission_id"] == sid
    assert events[0].payload["claim_text"] == saved.text

    second = client.post(endpoint, json=payload)
    assert second.status_code == 200
    assert second.json() == first.json()

    saved = get_claim_from_db(db_session, cid)
    assert saved.status == ClaimStatus.approved
    assert saved.updated_at == first_updated_at

    event_count = db_session.query(
        func.count(KafkaOutboxEvent.id)
    ).filter(
        KafkaOutboxEvent.aggregate_id == UUID(cid)
    ).scalar()

    assert event_count == 1

    count = db_session.query(
        func.count(Claim.id)
    ).filter(
        Claim.submission_id == UUID(sid)
    ).scalar()

    assert count == 1


def test_duplicate_approval_ids(client):
    sid = create_submission(client)["id"]
    cid = create_claims(
        client, sid, ["Test claim"]
    )["claims"][0]["id"]

    response = client.post(
        f"/submissions/{sid}/verify",
        json={"claim_ids": [cid, cid]},
    )

    assert response.status_code == 422


def test_empty_approval_request(client):
    sid = create_submission(client)["id"]

    response = client.post(
        f"/submissions/{sid}/verify",
        json={"claim_ids": []},
    )

    assert response.status_code == 422


# --------------------------------------------------
# 6. Application startup and database isolation
# --------------------------------------------------

def test_injected_startup_initializer():
    from fastapi.testclient import TestClient
    from services.gateway.main import create_app

    calls = []

    def test_initializer():
        calls.append("initialized")

    app = create_app(
        db_initializer=test_initializer,
        enable_outbox_dispatcher=False,
    )

    assert calls == []

    with TestClient(app) as test_client:
        assert calls == ["initialized"]

        response = test_client.get("/")
        assert response.status_code == 200

    assert calls == ["initialized"]


def test_api_database_isolation(client, db_session):
    from sqlalchemy import text

    database = db_session.execute(
        text("SELECT current_database()")
    ).scalar()

    assert database == "verifier_test"

    data = create_submission(client)

    saved = db_session.get(
        Submission, UUID(data["id"])
    )

    assert saved is not None
    assert saved.input_text == data["input_text"]


# --------------------------------------------------
# Document upload reliability
# --------------------------------------------------

def test_upload_pdf_persists_document_and_outbox_event(
    client, db_session, monkeypatch, tmp_path
):
    import services.gateway.routers.documents as documents_router

    monkeypatch.setattr(documents_router, "UPLOAD_DIR", tmp_path)

    response = client.post(
        "/documents/",
        files={"file": ("sample.pdf", b"%PDF-1.4\nTest PDF", "application/pdf")},
    )

    assert response.status_code == 202, response.text

    document_id = UUID(response.json()["document_id"])
    saved = db_session.get(Document, document_id, populate_existing=True)

    assert saved is not None
    assert saved.status == "queued"

    event = (
        db_session.query(OutboxEvent)
        .filter(OutboxEvent.aggregate_id == document_id)
        .one()
    )

    assert event.event_type == "document.ingestion.requested"
    assert event.status == "pending"
    assert event.attempts == 0
    assert event.payload["document_id"] == str(document_id)
    assert event.payload["file_path"] == str(tmp_path / f"{document_id}.pdf")
    assert (tmp_path / f"{document_id}.pdf").exists()


def test_multiple_uploads_create_separate_outbox_events(
    client, db_session, monkeypatch, tmp_path
):
    import services.gateway.routers.documents as documents_router

    monkeypatch.setattr(documents_router, "UPLOAD_DIR", tmp_path)

    document_ids = []

    for filename in ("first.pdf", "second.pdf"):
        response = client.post(
            "/documents/",
            files={"file": (filename, b"%PDF-1.4\nTest PDF", "application/pdf")},
        )

        assert response.status_code == 202, response.text
        document_ids.append(UUID(response.json()["document_id"]))

    assert document_ids[0] != document_ids[1]

    events = (
        db_session.query(OutboxEvent)
        .filter(OutboxEvent.aggregate_id.in_(document_ids))
        .all()
    )

    assert len(events) == 2

    events_by_document = {event.aggregate_id: event for event in events}

    for document_id in document_ids:
        event = events_by_document[document_id]
        assert event.status == "pending"
        assert event.payload["document_id"] == str(document_id)
        assert event.payload["file_path"] == str(
            tmp_path / f"{document_id}.pdf"
        )


def test_kafka_dispatcher_lifecycle(monkeypatch):
    import asyncio
    import threading

    from fastapi.testclient import TestClient
    import services.gateway.main as gateway_main

    started = threading.Event()
    stopped = threading.Event()
    producer_closed = []

    async def fake_kafka_loop():
        started.set()
        try:
            await asyncio.sleep(3600)
        finally:
            stopped.set()

    monkeypatch.setattr(
        gateway_main,
        "kafka_outbox_dispatch_loop",
        fake_kafka_loop,
    )
    monkeypatch.setattr(
        gateway_main,
        "close_kafka_producer",
        lambda: producer_closed.append(True),
    )

    app = gateway_main.create_app(
        db_initializer=lambda: None,
        enable_outbox_dispatcher=False,
        enable_kafka_dispatcher=True,
    )

    with TestClient(app):
        assert started.wait(timeout=3)

    assert stopped.wait(timeout=3)
    assert producer_closed == [True]

def test_kafka_worker_thread_lifecycle(monkeypatch):
    import threading

    from fastapi.testclient import TestClient
    import services.gateway.main as gateway_main
    import services.kafka_worker.worker as kafka_worker

    started = threading.Event()
    stop_received = threading.Event()

    def fake_run_worker(stop_event):
        started.set()
        stop_event.wait(timeout=5)
        if stop_event.is_set():
            stop_received.set()

    monkeypatch.setattr(
        kafka_worker,
        "run_worker",
        fake_run_worker,
    )

    async def fake_kafka_loop():
        import asyncio
        await asyncio.sleep(3600)

    monkeypatch.setattr(
        gateway_main,
        "kafka_outbox_dispatch_loop",
        fake_kafka_loop,
    )
    monkeypatch.setattr(
        gateway_main,
        "close_kafka_producer",
        lambda: None,
    )

    app = gateway_main.create_app(
        db_initializer=lambda: None,
        enable_outbox_dispatcher=False,
        enable_kafka_dispatcher=True,
    )

    with TestClient(app):
        assert started.wait(timeout=3)

    assert stop_received.wait(timeout=3)

def test_kafka_dispatcher_waits_for_inflight_dispatch_on_cancel(monkeypatch):
    import asyncio
    import pytest
    import services.gateway.main as gateway_main

    async def scenario():
        started = asyncio.Event()
        release = asyncio.Event()

        async def fake_run_in_threadpool(func):
            started.set()
            await release.wait()
            return True

        monkeypatch.setattr(
            gateway_main,
            "run_in_threadpool",
            fake_run_in_threadpool,
        )

        dispatcher = asyncio.create_task(
            gateway_main.kafka_outbox_dispatch_loop()
        )

        await started.wait()

        dispatcher.cancel()
        await asyncio.sleep(0)

        # Dispatcher must wait for the in-flight operation.
        assert not dispatcher.done()

        release.set()

        with pytest.raises(asyncio.CancelledError):
            await dispatcher

    asyncio.run(scenario())


# --------------------------------------------------
# Feedback API
# --------------------------------------------------

def test_create_feedback_and_kafka_outbox(client, db_session):
    sid = create_submission(client)["id"]
    cid = create_claims(
        client, sid, ["Feedback test claim"]
    )["claims"][0]["id"]

    verdict = Verdict(
        claim_id=UUID(cid),
        label=VerdictLabel.supported,
        explanation="Test verdict",
    )
    db_session.add(verdict)
    db_session.flush()

    response = client.post(
        f"/verdicts/{verdict.id}/feedback",
        json={"rating": 5, "comment": "Very helpful"},
    )

    assert response.status_code == 201, response.text
    data = response.json()

    saved = db_session.get(Feedback, UUID(data["id"]))
    assert saved is not None
    assert saved.verdict_id == verdict.id
    assert saved.rating == 5
    assert saved.comment == "Very helpful"

    event = db_session.query(KafkaOutboxEvent).filter_by(
        aggregate_id=saved.id,
        topic="feedback.given",
    ).one()

    assert event.payload["feedback_id"] == str(saved.id)
    assert event.payload["verdict_id"] == str(verdict.id)
    assert event.payload["rating"] == 5


def test_feedback_missing_verdict_returns_404(client):
    response = client.post(
        f"/verdicts/{uuid4()}/feedback",
        json={"rating": 5, "comment": "Test"},
    )

    assert response.status_code == 404


def test_feedback_invalid_rating_returns_422(client, db_session):
    sid = create_submission(client)["id"]
    cid = create_claims(
        client, sid, ["Invalid rating test"]
    )["claims"][0]["id"]

    verdict = Verdict(
        claim_id=UUID(cid),
        label=VerdictLabel.supported,
        explanation="Test verdict",
    )
    db_session.add(verdict)
    db_session.flush()

    response = client.post(
        f"/verdicts/{verdict.id}/feedback",
        json={"rating": 6},
    )

    assert response.status_code == 422
def test_outbox_dispatcher_lifecycle(monkeypatch):
    import asyncio
    import threading

    from fastapi.testclient import TestClient
    import services.gateway.main as gateway_main

    started = threading.Event()
    stopped = threading.Event()

    async def fake_outbox_loop():
        started.set()
        try:
            await asyncio.sleep(3600)
        finally:
            stopped.set()

    monkeypatch.setattr(
        gateway_main,
        "outbox_dispatch_loop",
        fake_outbox_loop,
    )

    app = gateway_main.create_app(
        db_initializer=lambda: None,
        enable_outbox_dispatcher=True,
        enable_kafka_dispatcher=False,
    )

    with TestClient(app):
        assert started.wait(timeout=3)

    assert stopped.wait(timeout=3)

def test_approval_rejected_when_kafka_disabled(
    client, db_session, monkeypatch
):
    monkeypatch.setattr(
        "services.gateway.routers.submissions.ENABLE_KAFKA",
        False,
    )

    sid = create_submission(client)["id"]
    cid = create_claims(
        client, sid, ["Test claim"]
    )["claims"][0]["id"]

    response = client.post(
        f"/submissions/{sid}/verify",
        json={"claim_ids": [cid]},
    )

    assert response.status_code == 503
    assert get_claim_from_db(
        db_session, cid
    ).status == ClaimStatus.draft

    event_count = db_session.query(
        func.count(KafkaOutboxEvent.id)
    ).filter(
        KafkaOutboxEvent.aggregate_id == UUID(cid)
    ).scalar()

    assert event_count == 0


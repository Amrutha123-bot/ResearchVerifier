from unittest.mock import MagicMock, patch

from common import qdrant_client


def test_delete_document_vectors_scopes_to_document_and_worker():
    client = MagicMock()
    client.collection_exists.return_value = True

    with patch.object(qdrant_client, "get_qdrant", return_value=client):
        qdrant_client.delete_document_vectors("document-123", "worker-abc")

    client.delete.assert_called_once()
    selector = client.delete.call_args.kwargs["points_selector"]

    conditions = {
        condition.key: condition.match.value
        for condition in selector.must
    }

    assert conditions == {
        "document_id": "document-123",
        "owner_token": "worker-abc",
    }
    client.close.assert_called_once()


def test_delete_document_vectors_without_worker_scopes_to_document_only():
    client = MagicMock()
    client.collection_exists.return_value = True

    with patch.object(qdrant_client, "get_qdrant", return_value=client):
        qdrant_client.delete_document_vectors("document-123")

    client.delete.assert_called_once()
    selector = client.delete.call_args.kwargs["points_selector"]

    conditions = {
        condition.key: condition.match.value
        for condition in selector.must
    }

    assert conditions == {"document_id": "document-123"}
    client.close.assert_called_once()


def test_delete_document_vectors_skips_missing_collection():
    client = MagicMock()
    client.collection_exists.return_value = False

    with patch.object(qdrant_client, "get_qdrant", return_value=client):
        qdrant_client.delete_document_vectors("document-123", "worker-abc")

    client.delete.assert_not_called()
    client.close.assert_called_once()

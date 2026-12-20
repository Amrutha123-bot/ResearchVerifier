"""Unit tests for hybrid retrieval with reranking."""

from unittest.mock import patch

import pytest

from services.agent_service.retrieval import retrieve_evidence


@pytest.fixture(autouse=True)
def mock_reranker():
    """Avoid loading the actual cross-encoder model."""
    with patch(
        "services.agent_service.retrieval.rerank_results",
        side_effect=lambda query, results, limit: results[:limit],
    ) as mock:
        yield mock


class TestRetrieveEvidenceInputValidation:

    @pytest.mark.parametrize("query", ["", "   ", None])
    def test_invalid_query(self, query):
        with pytest.raises(ValueError, match="Query must not be blank"):
            retrieve_evidence(query)

    @pytest.mark.parametrize("limit", [0, -1, 2.5, "5", None, True])
    def test_invalid_limit(self, limit):
        with pytest.raises(
            ValueError, match="limit must be a positive integer"
        ):
            retrieve_evidence("test query", limit=limit)


class TestRetrieveEvidenceSuccessful:

    def test_successful_retrieval(self):
        candidates = [
            {
                "score": 0.92,
                "document_id": "doc-abc123",
                "page": 1,
                "chunk_index": 0,
                "text": "Relevant passage.",
            }
        ]

        with patch(
            "services.agent_service.retrieval.hybrid_search",
            return_value=candidates,
        ) as mock_search:
            results = retrieve_evidence("test claim", limit=1)

            assert results == candidates
            mock_search.assert_called_once_with(
                query="test claim",
                limit=2,
                document_id=None,
            )

    def test_multiple_results(self):
        candidates = [
            {"text": "First passage", "score": 0.88},
            {"text": "Second passage", "score": 0.75},
            {"text": "Third passage", "score": 0.60},
        ]

        with patch(
            "services.agent_service.retrieval.hybrid_search",
            return_value=candidates,
        ):
            results = retrieve_evidence("test claim", limit=2)

            assert len(results) == 2
            assert results == candidates[:2]

    def test_default_limit(self):
        with patch(
            "services.agent_service.retrieval.hybrid_search",
            return_value=[],
        ) as mock_search:
            retrieve_evidence("test claim")

            mock_search.assert_called_once_with(
                query="test claim",
                limit=10,
                document_id=None,
            )


class TestDocumentIdFilter:

    def test_document_id_passed_through(self):
        with patch(
            "services.agent_service.retrieval.hybrid_search",
            return_value=[],
        ) as mock_search:
            retrieve_evidence(
                "test claim", document_id="doc-123"
            )

            mock_search.assert_called_once_with(
                query="test claim",
                limit=10,
                document_id="doc-123",
            )


class TestRerankingIntegration:

    def test_reranker_receives_candidates(self, mock_reranker):
        candidates = [
            {"text": "First passage"},
            {"text": "Second passage"},
        ]

        with patch(
            "services.agent_service.retrieval.hybrid_search",
            return_value=candidates,
        ):
            retrieve_evidence("test claim", limit=2)

            mock_reranker.assert_called_once_with(
                query="test claim",
                results=candidates,
                limit=2,
            )

    def test_empty_results(self):
        with patch(
            "services.agent_service.retrieval.hybrid_search",
            return_value=[],
        ):
            assert retrieve_evidence("test claim") == []

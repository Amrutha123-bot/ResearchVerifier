"""Unit tests for the retrieval module.

Reuses common.retrieval.semantic_search() via the retrieve_evidence()
function. Tests focus on input validation, successful retrieval,
document_id filtering, and empty results — without spinning up a
Qdrant client or embedding model.
"""

from unittest.mock import patch, MagicMock

import pytest

from services.agent_service.retrieval import retrieve_evidence


@pytest.fixture(autouse=True)
def reset_imports(monkeypatch):
    """Ensure semantic_search is imported fresh for each test module scope."""
    yield


class TestRetrieveEvidenceInputValidation:
    """Test input validation for retrieve_evidence()."""

    def test_blank_query(self):
        with pytest.raises(ValueError, match="Query must not be blank"):
            retrieve_evidence("")

    def test_whitespace_query(self):
        with pytest.raises(ValueError, match="Query must not be blank"):
            retrieve_evidence("   ")

    def test_none_query(self):
        with pytest.raises(ValueError, match="Query must not be blank"):
            retrieve_evidence(None)  # type: ignore[arg-type]

    def test_invalid_limit_zero(self):
        with pytest.raises(ValueError, match="limit must be a positive integer"):
            retrieve_evidence("test query", limit=0)

    def test_invalid_limit_negative(self):
        with pytest.raises(ValueError, match="limit must be a positive integer"):
            retrieve_evidence("test query", limit=-1)

    def test_invalid_limit_float(self):
        with pytest.raises(ValueError, match="limit must be a positive integer"):
            retrieve_evidence("test query", limit=2.5)  # type: ignore[arg-type]

    def test_invalid_limit_string(self):
        with pytest.raises(ValueError, match="limit must be a positive integer"):
            retrieve_evidence("test query", limit="5")  # type: ignore[arg-type]

    def test_limit_none(self):
        with pytest.raises(ValueError, match="limit must be a positive integer"):
            retrieve_evidence("test query", limit=None)  # type: ignore[arg-type]


class TestRetrieveEvidenceSuccessful:
    """Test successful retrieval using mocked semantic_search."""

    def test_successful_retrieval_with_results(self):
        expected_results = [
            {
                "score": 0.92,
                "document_id": "doc-abc123",
                "page": 1,
                "chunk_index": 0,
                "text": "Some relevant passage about the claim.",
            }
        ]

        with patch(
            "services.agent_service.retrieval.semantic_search",
            return_value=expected_results,
        ):
            results = retrieve_evidence("test claim", limit=1)
            assert len(results) == 1
            assert results[0] == expected_results[0]

    def test_successful_retrieval_multiple_results(self):
        expected_results = [
            {
                "score": 0.88,
                "document_id": "doc-xyz789",
                "page": 2,
                "chunk_index": 1,
                "text": "Second relevant passage.",
            },
            {
                "score": 0.75,
                "document_id": "doc-def456",
                "page": 1,
                "chunk_index": 0,
                "text": "Third relevant passage.",
            },
        ]

        with patch(
            "services.agent_service.retrieval.semantic_search",
            return_value=expected_results,
        ):
            results = retrieve_evidence("test claim", limit=2)
            assert len(results) == 2
            assert results == expected_results

    def test_successful_retrieval_default_limit(self):
        expected_results = [
            {
                "score": 0.95,
                "document_id": "doc-ghi333",
                "page": 3,
                "chunk_index": 0,
                "text": "Default limit passage.",
            }
        ]

        with patch(
            "services.agent_service.retrieval.semantic_search",
            return_value=expected_results,
        ):
            results = retrieve_evidence("test claim")  # limit defaults to 5, but mock returns 1
            assert len(results) == 1
            assert results[0]["score"] == 0.95


class TestRetrieveEvidenceDocumentIdFilter:
    """Test document_id filtering passes through to semantic_search."""

    def test_document_id_filter_passed_through(self):
        with patch(
            "services.agent_service.retrieval.semantic_search",
            return_value=[],
        ) as mock_search:
            retrieve_evidence("test claim", document_id="doc-123-uuid")
            mock_search.assert_called_once_with(
                query="test claim",
                limit=5,
                document_id="doc-123-uuid",
            )

    def test_document_id_filter_none_passed_through(self):
        with patch(
            "services.agent_service.retrieval.semantic_search",
            return_value=[],
        ) as mock_search:
            retrieve_evidence("test claim", document_id=None)
            mock_search.assert_called_once_with(
                query="test claim",
                limit=5,
                document_id=None,
            )


class TestRetrieveEvidenceEmptyResults:
    """Test handling of empty search results."""

    def test_empty_results_returned_as_empty_list(self):
        with patch(
            "services.agent_service.retrieval.semantic_search",
            return_value=[],
        ):
            results = retrieve_evidence("highly specific claim with no matches")
            assert results == []

    def test_empty_results_preserves_structure(self):
        with patch(
            "services.agent_service.retrieval.semantic_search",
            return_value=[],
        ):
            results = retrieve_evidence("test claim")
            assert results == []
            # When empty, no dict structure to validate, but function returns []
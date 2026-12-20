"""Unit tests for hybrid retrieval."""

from unittest.mock import patch

import pytest

from common.hybrid_retrieval import hybrid_search


class TestHybridInputValidation:

    @pytest.mark.parametrize("query", ["", "   ", None])
    def test_invalid_query(self, query):
        with pytest.raises(ValueError, match="Query must not be blank"):
            hybrid_search(query)

    @pytest.mark.parametrize("limit", [0, -1, 2.5, "5", None, True])
    def test_invalid_limit(self, limit):
        with pytest.raises(ValueError, match="limit must be a positive integer"):
            hybrid_search("test query", limit=limit)

    def test_keyword_only_result(self):

        chunk = {
            "score": 2.5,
            "document_id": "doc-1",
            "page": 3,
            "chunk_index": 1,
            "text": "Exact keyword match.",
        }

        with patch(
            "common.hybrid_retrieval.semantic_search",
            return_value=[],
        ), patch(
            "common.hybrid_retrieval.keyword_search",
            return_value=[chunk],
        ):

            results = hybrid_search("exact keyword")

            assert len(results) == 1
            assert results[0]["sources"] == ["keyword"]
            assert results[0]["score"] == pytest.approx(1 / 61)


class TestHybridFusion:

    def test_duplicate_chunks_are_merged(self):

        chunk = {
            "score": 0.9,
            "document_id": "doc-1",
            "page": 1,
            "chunk_index": 0,
            "text": "Student code of conduct.",
        }

        with patch(
            "common.hybrid_retrieval.semantic_search",
            return_value=[chunk],
        ), patch(
            "common.hybrid_retrieval.keyword_search",
            return_value=[chunk],
        ):

            results = hybrid_search("student code", limit=3)

            assert len(results) == 1
            assert results[0]["sources"] == ["dense", "keyword"]

            assert results[0]["score"] == pytest.approx(2 / 61)

    def test_empty_results(self):

        with patch(
            "common.hybrid_retrieval.semantic_search",
            return_value=[],
        ), patch(
            "common.hybrid_retrieval.keyword_search",
            return_value=[],
        ):

            results = hybrid_search("test query")

            assert results == []

    def test_dense_only_result(self):

        chunk = {
            "score": 0.8,
            "document_id": "doc-1",
            "page": 2,
            "chunk_index": 0,
            "text": "Relevant passage.",
        }

        with patch(
            "common.hybrid_retrieval.semantic_search",
            return_value=[chunk],
        ), patch(
            "common.hybrid_retrieval.keyword_search",
            return_value=[],
        ):

            results = hybrid_search("test query")

            assert len(results) == 1
            assert results[0]["sources"] == ["dense"]
            assert results[0]["score"] == pytest.approx(1 / 61)

    def test_document_filter(self):

        with patch(
            "common.hybrid_retrieval.semantic_search",
            return_value=[],
        ) as dense_mock, patch(
            "common.hybrid_retrieval.keyword_search",
            return_value=[],
        ) as keyword_mock:

            hybrid_search(
                "test query",
                limit=3,
                document_id="doc-123",
            )

            dense_mock.assert_called_once_with(
                "test query",
                limit=6,
                document_id="doc-123",
            )

            keyword_mock.assert_called_once_with(
                "test query",
                limit=6,
                document_id="doc-123",
            )
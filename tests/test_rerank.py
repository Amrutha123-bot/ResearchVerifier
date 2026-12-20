"""Unit tests for cross-encoder reranking."""

from unittest.mock import patch, MagicMock

import pytest

from common.rerank import rerank_results


class TestRerankInputValidation:

    @pytest.mark.parametrize("query", ["", "   ", None])
    def test_invalid_query(self, query):
        with pytest.raises(ValueError, match="Query must not be blank"):
            rerank_results(query, [])

    @pytest.mark.parametrize("limit", [0, -1, 2.5, "5", None, True])
    def test_invalid_limit(self, limit):
        with pytest.raises(ValueError, match="limit must be a positive integer"):
            rerank_results("test query", [], limit=limit)


class TestRerankResults:

    def test_empty_results(self):

        with patch("common.rerank.get_reranker") as mock_model:

            results = rerank_results("test query", [])

            assert results == []
            mock_model.assert_not_called()

    def test_relevance_order(self):

        candidates = [
            {"text": "Unrelated passage.", "score": 0.9},
            {"text": "Relevant passage.", "score": 0.8},
        ]

        model = MagicMock()
        model.predict.return_value = [-2.0, 5.0]

        with patch("common.rerank.get_reranker", return_value=model):

            results = rerank_results("test query", candidates)

            assert results[0]["text"] == "Relevant passage."
            assert results[0]["rerank_score"] == 5.0
            assert results[0]["score"] == 0.8
            assert results[1]["rerank_score"] == -2.0

            model.predict.assert_called_once_with([
                ("test query", "Unrelated passage."),
                ("test query", "Relevant passage."),
            ])

    def test_result_limit(self):

        candidates = [
            {"text": "First passage.", "score": 0.9},
            {"text": "Second passage.", "score": 0.8},
            {"text": "Third passage.", "score": 0.7},
        ]

        model = MagicMock()
        model.predict.return_value = [1.0, 5.0, 3.0]

        with patch("common.rerank.get_reranker", return_value=model):

            results = rerank_results("test query", candidates, limit=2)

            assert len(results) == 2
            assert results[0]["text"] == "Second passage."
            assert results[1]["text"] == "Third passage."

    def test_mismatched_score_count(self):

        candidates = [
            {"text": "First passage.", "score": 0.9},
            {"text": "Second passage.", "score": 0.8},
        ]

        model = MagicMock()
        model.predict.return_value = [1.0]

        with patch("common.rerank.get_reranker", return_value=model):

            with pytest.raises(
                RuntimeError,
                match="different number of scores",
            ):
                rerank_results("test query", candidates)
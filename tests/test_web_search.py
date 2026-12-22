import json
from unittest.mock import MagicMock, patch

import pytest
from redis.exceptions import RedisError

from common.config import TAVILY_CACHE_TTL
from services.agent_service.web_search import (
    build_tavily_cache_key,
    web_search,
)


@pytest.fixture
def mock_redis():
    with patch("services.agent_service.web_search.get_redis") as factory:
        client = MagicMock()
        client.__enter__.return_value = client
        client.__exit__.return_value = False
        client.get.return_value = None

        factory.return_value = client

        yield client


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_successful_search(mock_client, mock_redis):
    mock_client.return_value.search.return_value = {
        "results": [{
            "title": "Test Source",
            "url": "https://example.com",
            "content": "Sample evidence",
            "score": 0.9,
        }]
    }

    results = web_search("test claim", limit=2)

    assert len(results) == 1
    assert results[0]["source"] == "web"
    assert results[0]["text"] == "Sample evidence"
    assert results[0]["score"] == 0.9

    mock_client.return_value.search.assert_called_once_with(
        query="test claim",
        max_results=2,
        search_depth="basic",
    )

    mock_redis.set.assert_called_once()
    assert mock_redis.set.call_args.kwargs["ex"] == TAVILY_CACHE_TTL


@patch.dict("os.environ", {"TAVILY_API_KEY": ""})
def test_missing_api_key(mock_redis):
    with pytest.raises(ValueError, match="TAVILY_API_KEY"):
        web_search("test claim")


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_empty_results(mock_client, mock_redis):
    mock_client.return_value.search.return_value = {
        "results": []
    }

    assert web_search("test claim") == []

    mock_redis.set.assert_called_once()


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_api_failure(mock_client, mock_redis):
    mock_client.return_value.search.side_effect = RuntimeError(
        "API failure"
    )

    with pytest.raises(RuntimeError, match="API failure"):
        web_search("test claim")

    mock_redis.set.assert_not_called()


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_filter_social_media_sources(mock_client, mock_redis):
    mock_client.return_value.search.return_value = {
        "results": [
            {
                "title": "Instagram Post",
                "url": "https://www.instagram.com/p/example",
                "content": "Social media content",
                "score": 0.95,
            },
            {
                "title": "Japan Capital",
                "url": "https://www.britannica.com/place/Tokyo",
                "content": "Tokyo is the capital of Japan.",
                "score": 0.90,
            },
        ]
    }

    results = web_search("The capital of Japan is Tokyo.")

    assert len(results) == 1
    assert "instagram.com" not in results[0]["url"]


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_filter_social_media_subdomains(mock_client, mock_redis):
    mock_client.return_value.search.return_value = {
        "results": [
            {
                "title": "Instagram",
                "url": "https://m.instagram.com/post",
                "content": "Social media",
                "score": 0.95,
            },
            {
                "title": "Research",
                "url": "https://example.com/research",
                "content": "Research evidence",
                "score": 0.90,
            },
        ]
    }

    results = web_search("test claim")

    assert len(results) == 1
    assert results[0]["url"] == "https://example.com/research"


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_allow_domain_that_only_contains_blocked_name(
    mock_client,
    mock_redis,
):
    mock_client.return_value.search.return_value = {
        "results": [{
            "title": "Example Research",
            "url": "https://instagram.com.example.org/research",
            "content": "Valid research evidence",
            "score": 0.8,
        }]
    }

    results = web_search("test claim")

    assert len(results) == 1
    assert results[0]["url"] == (
        "https://instagram.com.example.org/research"
    )


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_cache_hit_skips_tavily(mock_client, mock_redis):
    cached_evidence = [{
        "source": "web",
        "title": "Cached Source",
        "url": "https://example.com",
        "text": "Cached evidence",
        "score": 0.9,
    }]

    mock_redis.get.return_value = json.dumps(cached_evidence)

    results = web_search("test claim")

    assert results == cached_evidence
    mock_client.assert_not_called()
    mock_redis.set.assert_not_called()


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_redis_read_failure_falls_back_to_tavily(
    mock_client,
    mock_redis,
):
    mock_redis.get.side_effect = RedisError("Redis unavailable")

    mock_client.return_value.search.return_value = {
        "results": [{
            "title": "Live Source",
            "url": "https://example.com",
            "content": "Live evidence",
            "score": 0.8,
        }]
    }

    results = web_search("test claim")

    assert len(results) == 1
    assert results[0]["text"] == "Live evidence"
    mock_client.return_value.search.assert_called_once()


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_redis_write_failure_does_not_break_search(
    mock_client,
    mock_redis,
):
    mock_redis.set.side_effect = RedisError("Redis unavailable")

    mock_client.return_value.search.return_value = {
        "results": [{
            "title": "Live Source",
            "url": "https://example.com",
            "content": "Live evidence",
            "score": 0.8,
        }]
    }

    results = web_search("test claim")

    assert len(results) == 1
    assert results[0]["text"] == "Live evidence"


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_corrupted_cache_falls_back_to_tavily(
    mock_client,
    mock_redis,
):
    mock_redis.get.return_value = "{invalid-json"

    mock_client.return_value.search.return_value = {
        "results": [{
            "title": "Live Source",
            "url": "https://example.com",
            "content": "Fresh evidence",
            "score": 0.85,
        }]
    }

    results = web_search("test claim")

    assert len(results) == 1
    assert results[0]["text"] == "Fresh evidence"
    mock_client.return_value.search.assert_called_once()


def test_cache_key_changes_with_query_limit_and_depth():
    base_key = build_tavily_cache_key(
        "test claim",
        5,
        "basic",
    )

    different_query = build_tavily_cache_key(
        "different claim",
        5,
        "basic",
    )

    different_limit = build_tavily_cache_key(
        "test claim",
        10,
        "basic",
    )

    different_depth = build_tavily_cache_key(
        "test claim",
        5,
        "advanced",
    )

    assert base_key != different_query
    assert base_key != different_limit
    assert base_key != different_depth


def test_cache_key_normalizes_query_whitespace():
    first_key = build_tavily_cache_key("  test claim  ", 5)
    second_key = build_tavily_cache_key("test claim", 5)

    assert first_key == second_key
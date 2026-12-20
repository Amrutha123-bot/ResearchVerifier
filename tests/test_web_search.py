import pytest
from unittest.mock import patch
from services.agent_service.web_search import web_search


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_successful_search(mock_client):
    mock_client.return_value.search.return_value = {
        "results": [{
            "title": "Test Source",
            "url": "https://example.com",
            "content": "Sample evidence",
            "score": 0.9
        }]
    }

    results = web_search("test claim", limit=2)

    assert len(results) == 1
    assert results[0]["source"] == "web"
    assert results[0]["text"] == "Sample evidence"
    assert results[0]["score"] == 0.9


@patch.dict("os.environ", {"TAVILY_API_KEY": ""})
def test_missing_api_key():
    with pytest.raises(ValueError, match="TAVILY_API_KEY"):
        web_search("test claim")


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_empty_results(mock_client):
    mock_client.return_value.search.return_value = {
        "results": []
    }

    assert web_search("test claim") == []


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_api_failure(mock_client):
    mock_client.return_value.search.side_effect = RuntimeError(
        "API failure"
    )

    with pytest.raises(RuntimeError, match="API failure"):
        web_search("test claim")


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_filter_social_media_sources(mock_client):
    mock_client.return_value.search.return_value = {
        "results": [
            {
                "title": "Instagram Post",
                "url": "https://www.instagram.com/p/example",
                "content": "Social media content",
                "score": 0.95
            },
            {
                "title": "Japan Capital",
                "url": "https://www.britannica.com/place/Tokyo",
                "content": "Tokyo is the capital of Japan.",
                "score": 0.90
            }
        ]
    }

    results = web_search("The capital of Japan is Tokyo.")

    assert len(results) == 1
    assert "instagram.com" not in results[0]["url"]


@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_filter_social_media_subdomains(mock_client):
    mock_client.return_value.search.return_value = {
        "results": [
            {
                "title": "Instagram",
                "url": "https://m.instagram.com/post",
                "content": "Social media",
                "score": 0.95
            },
            {
                "title": "Research",
                "url": "https://example.com/research",
                "content": "Research evidence",
                "score": 0.90
            }
        ]
    }

    results = web_search("test claim")

    assert len(results) == 1
    assert results[0]["url"] == "https://example.com/research"

@patch.dict("os.environ", {"TAVILY_API_KEY": "test-key"})
@patch("services.agent_service.web_search.TavilyClient")
def test_allow_domain_that_only_contains_blocked_name(mock_client):
    mock_client.return_value.search.return_value = {
        "results": [{
            "title": "Example Research",
            "url": "https://instagram.com.example.org/research",
            "content": "Valid research evidence",
            "score": 0.8
        }]
    }

    results = web_search("test claim")

    assert len(results) == 1
    assert results[0]["url"] == (
        "https://instagram.com.example.org/research"
    )
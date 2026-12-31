import json
from common.config import VERDICT_CACHE_TTL
from unittest.mock import MagicMock, patch
from services.agent_service.verification import build_verdict_cache_key
import pytest
from services.agent_service.verification import (
    verify_claim,
    verify_with_evidence,
)


SAMPLE_EVIDENCE = [
    {
        "score": 0.89,
        "document_id": "doc-123",
        "page": 3,
        "chunk_index": 1,
        "text": "The university was established in 2017.",
    }
]

@patch("services.agent_service.verification.get_redis")
@patch("services.agent_service.verification.generate")
@patch("services.agent_service.verification.retrieve_evidence")
def test_successful_verification(mock_retrieval, mock_generate, mock_get_redis):
    redis_client = MagicMock()
    redis_client.__enter__.return_value = redis_client
    redis_client.get.return_value = None
    mock_get_redis.return_value = redis_client
    mock_retrieval.return_value = SAMPLE_EVIDENCE
    mock_generate.return_value = json.dumps({
        "verdict": "supported",
        "explanation": "The evidence supports the claim.",
        "confidence": 0.92,
    })

    result = verify_claim("The university was established in 2017.")

    assert result["verdict"] == "supported"
    assert result["confidence"] == 0.92
    assert result["evidence"] == SAMPLE_EVIDENCE
    mock_generate.assert_called_once()


@patch("services.agent_service.verification.generate")
@patch("services.agent_service.verification.retrieve_evidence")
def test_empty_evidence_skips_llm(mock_retrieval, mock_generate):
    mock_retrieval.return_value = []

    result = verify_claim("Unknown claim")

    assert result["verdict"] == "not_enough_info"
    assert result["confidence"] is None
    assert result["evidence"] == []
    mock_generate.assert_not_called()


@pytest.mark.parametrize("claim", ["", "   ", None, 123])
def test_invalid_claim(claim):
    with pytest.raises(ValueError, match="Claim must not be blank"):
        verify_claim(claim)


@patch("services.agent_service.verification.retrieve_evidence")
def test_invalid_evidence_raises_error(mock_retrieval):
    mock_retrieval.return_value = [{"text": ""}]

    with pytest.raises(RuntimeError, match="invalid text"):
        verify_claim("Test claim")



@pytest.mark.parametrize(
    "response",
    [
        "not valid json",
        '{"verdict": "supported"',
        '["supported", "explanation"]',
    ],
)
@patch("services.agent_service.verification.generate")
@patch("services.agent_service.verification.retrieve_evidence")
def test_invalid_llm_response(mock_retrieval, mock_generate, response):
    mock_retrieval.return_value = SAMPLE_EVIDENCE
    mock_generate.return_value = response

    with pytest.raises(RuntimeError):
        verify_claim("Test claim")


@pytest.mark.parametrize(
    "verdict",
    ["unknown", "", None, [], 123],
)
@patch("services.agent_service.verification.generate")
@patch("services.agent_service.verification.retrieve_evidence")
def test_invalid_verdict(mock_retrieval, mock_generate, verdict):
    mock_retrieval.return_value = SAMPLE_EVIDENCE
    mock_generate.return_value = json.dumps({
        "verdict": verdict,
        "explanation": "Test explanation",
        "confidence": 0.8,
    })

    with pytest.raises(RuntimeError, match="invalid verdict"):
        verify_claim("Test claim")


@pytest.mark.parametrize(
    "explanation",
    ["", "   ", None, 123],
)
@patch("services.agent_service.verification.generate")
@patch("services.agent_service.verification.retrieve_evidence")
def test_invalid_explanation(mock_retrieval, mock_generate, explanation):
    mock_retrieval.return_value = SAMPLE_EVIDENCE
    mock_generate.return_value = json.dumps({
        "verdict": "supported",
        "explanation": explanation,
        "confidence": 0.8,
    })

    with pytest.raises(RuntimeError, match="invalid explanation"):
        verify_claim("Test claim")


@pytest.mark.parametrize(
    "confidence",
    [True, False, -0.1, 1.1, float("nan"), float("inf"), float("-inf"), "0.8"],
)
@patch("services.agent_service.verification.generate")
@patch("services.agent_service.verification.retrieve_evidence")
def test_invalid_confidence(mock_retrieval, mock_generate, confidence):
    mock_retrieval.return_value = SAMPLE_EVIDENCE
    mock_generate.return_value = json.dumps({
        "verdict": "supported",
        "explanation": "Test explanation",
        "confidence": confidence,
    })

    with pytest.raises(RuntimeError, match="invalid confidence"):
        verify_claim("Test claim")


@patch("services.agent_service.verification.generate")
@patch("services.agent_service.verification.retrieve_evidence")
def test_llm_api_failure_propagates(mock_retrieval, mock_generate):
    mock_retrieval.return_value = SAMPLE_EVIDENCE
    mock_generate.side_effect = RuntimeError("Groq API call failed")

    with pytest.raises(RuntimeError, match="Groq API call failed"):
        verify_claim("Test claim")

from services.agent_service.verification import verify_with_evidence


WEB_EVIDENCE = [
    {
        "source": "web",
        "title": "University History",
        "url": "https://example.com/history",
        "text": "The university was established in 2017.",
        "score": 0.95,
    }
]

@patch("services.agent_service.verification.get_redis")
@patch("services.agent_service.verification.generate")
def test_web_evidence_verification(mock_generate, mock_get_redis):
    redis_client = MagicMock()
    redis_client.__enter__.return_value = redis_client
    redis_client.get.return_value = None
    mock_get_redis.return_value = redis_client
    mock_generate.return_value = json.dumps({
        "verdict": "supported",
        "explanation": "The web evidence supports the claim.",
        "confidence": 0.9,
    })

    result = verify_with_evidence(
        "The university was established in 2017.",
        WEB_EVIDENCE,
    )

    assert result["verdict"] == "supported"
    assert result["confidence"] == 0.9
    assert result["evidence"] == WEB_EVIDENCE

    mock_generate.assert_called_once()


@pytest.mark.parametrize("url", ["", "   ", None, 123])
def test_invalid_web_evidence_url(url):
    evidence = [{
        "source": "web",
        "url": url,
        "text": "Sample evidence.",
    }]

    with pytest.raises(RuntimeError, match="invalid URL"):
        verify_with_evidence("Test claim", evidence)

@patch("services.agent_service.verification.get_redis")
@patch("services.agent_service.verification.generate")
def test_mixed_document_and_web_evidence(mock_generate, mock_get_redis):
    redis_client = MagicMock()
    redis_client.__enter__.return_value = redis_client
    redis_client.get.return_value = None
    mock_get_redis.return_value = redis_client
    mixed_evidence = SAMPLE_EVIDENCE + WEB_EVIDENCE

    mock_generate.return_value = json.dumps({
        "verdict": "supported",
        "explanation": "Both sources support the claim.",
        "confidence": 0.95,
    })

    result = verify_with_evidence(
        "The university was established in 2017.",
        mixed_evidence,
    )

    assert result["verdict"] == "supported"
    assert result["evidence"] == mixed_evidence

    prompt = mock_generate.call_args.kwargs["messages"][1]["content"]

    assert "doc-123" in prompt
    assert "https://example.com/history" in prompt
    assert "Page: 3" in prompt

    mock_generate.assert_called_once()


@patch("services.agent_service.verification.generate")
@patch("services.agent_service.verification.get_redis")
def test_verdict_cache_hit(mock_get_redis, mock_generate):
    cached_result = {
        "verdict": "supported",
        "explanation": "The cached evidence supports the claim.",
        "confidence": 0.92,
        "evidence": SAMPLE_EVIDENCE,
    }

    redis_client = MagicMock()
    redis_client.__enter__.return_value = redis_client
    redis_client.get.return_value = json.dumps(cached_result)

    mock_get_redis.return_value = redis_client

    result = verify_with_evidence(
        "The university was established in 2017.",
        SAMPLE_EVIDENCE,
    )

    assert result == cached_result
    mock_generate.assert_not_called()
    redis_client.get.assert_called_once()

@patch("services.agent_service.verification.generate")
@patch("services.agent_service.verification.get_redis")
def test_verdict_cache_miss(mock_get_redis, mock_generate):
    redis_client = MagicMock()
    redis_client.__enter__.return_value = redis_client
    redis_client.get.return_value = None

    mock_get_redis.return_value = redis_client

    mock_generate.return_value = json.dumps({
        "verdict": "supported",
        "explanation": "The evidence supports the claim.",
        "confidence": 0.92,
    })

    result = verify_with_evidence(
        "The university was established in 2017.",
        SAMPLE_EVIDENCE,
    )

    assert result["verdict"] == "supported"
    assert result["confidence"] == 0.92

    redis_client.get.assert_called_once()
    mock_generate.assert_called_once()
    redis_client.set.assert_called_once()
    assert redis_client.set.call_args.kwargs["ex"] == VERDICT_CACHE_TTL


@patch("services.agent_service.verification.generate")
@patch("services.agent_service.verification.get_redis")
def test_redis_read_failure_falls_back_to_llm(
    mock_get_redis,
    mock_generate,
):
    from redis.exceptions import ConnectionError

    mock_get_redis.side_effect = ConnectionError(
        "Redis server unavailable"
    )

    mock_generate.return_value = json.dumps({
        "verdict": "supported",
        "explanation": "The evidence supports the claim.",
        "confidence": 0.92,
    })

    result = verify_with_evidence(
        "The university was established in 2017.",
        SAMPLE_EVIDENCE,
    )

    assert result["verdict"] == "supported"
    mock_generate.assert_called_once()

@patch("services.agent_service.verification.generate")
@patch("services.agent_service.verification.get_redis")
def test_redis_write_failure_does_not_break_verification(
    mock_get_redis,
    mock_generate,
):
    from redis.exceptions import ConnectionError

    redis_client = MagicMock()
    redis_client.__enter__.return_value = redis_client

    redis_client.get.return_value = None
    redis_client.set.side_effect = ConnectionError(
        "Redis write failed"
    )

    mock_get_redis.return_value = redis_client

    mock_generate.return_value = json.dumps({
        "verdict": "supported",
        "explanation": "The evidence supports the claim.",
        "confidence": 0.92,
    })

    result = verify_with_evidence(
        "The university was established in 2017.",
        SAMPLE_EVIDENCE,
    )

    assert result["verdict"] == "supported"
    mock_generate.assert_called_once()
    redis_client.set.assert_called_once()

@patch("services.agent_service.verification.generate")
@patch("services.agent_service.verification.get_redis")
def test_corrupted_cache_falls_back_to_llm(
    mock_get_redis,
    mock_generate,
):
    redis_client = MagicMock()
    redis_client.__enter__.return_value = redis_client

    redis_client.get.return_value = "this is not valid JSON"
    mock_get_redis.return_value = redis_client

    mock_generate.return_value = json.dumps({
        "verdict": "supported",
        "explanation": "The evidence supports the claim.",
        "confidence": 0.92,
    })

    result = verify_with_evidence(
        "The university was established in 2017.",
        SAMPLE_EVIDENCE,
    )

    assert result["verdict"] == "supported"
    mock_generate.assert_called_once()
    redis_client.set.assert_called_once()


@patch("services.agent_service.verification.get_model_name")
def test_different_models_produce_different_cache_keys(mock_model):
    mock_model.return_value = "model-a"
    first_key = build_verdict_cache_key(
        "The university was established in 2017.",
        SAMPLE_EVIDENCE,
    )

    mock_model.return_value = "model-b"
    second_key = build_verdict_cache_key(
        "The university was established in 2017.",
        SAMPLE_EVIDENCE,
    )

    assert first_key != second_key


def test_different_prompt_versions_produce_different_cache_keys():
    import services.agent_service.verification as verification

    first_key = build_verdict_cache_key(
        "The university was established in 2017.",
        SAMPLE_EVIDENCE,
    )

    original_version = verification.VERIFICATION_PROMPT_VERSION

    try:
        verification.VERIFICATION_PROMPT_VERSION = "test-version"

        second_key = build_verdict_cache_key(
            "The university was established in 2017.",
            SAMPLE_EVIDENCE,
        )
    finally:
        verification.VERIFICATION_PROMPT_VERSION = original_version

    assert first_key != second_key
    
def test_different_evidence_produces_different_cache_keys():
    first_key = build_verdict_cache_key(
        "The university was established in 2017.",
        SAMPLE_EVIDENCE,
    )

    changed_evidence = [
        {
            **SAMPLE_EVIDENCE[0],
            "text": "The university was established in 2018.",
        }
    ]

    second_key = build_verdict_cache_key(
        "The university was established in 2017.",
        changed_evidence,
    )

    assert first_key != second_key


@patch("services.agent_service.verification.generate")
@patch("services.agent_service.verification.get_redis")
def test_invalid_llm_response_is_not_cached(
    mock_get_redis,
    mock_generate,
):
    redis_client = MagicMock()
    redis_client.__enter__.return_value = redis_client
    redis_client.get.return_value = None

    mock_get_redis.return_value = redis_client

    mock_generate.return_value = json.dumps({
        "verdict": "maybe",
        "explanation": "Uncertain result.",
        "confidence": 0.5,
    })

    with pytest.raises(RuntimeError, match="invalid verdict"):
        verify_with_evidence(
            "The university was established in 2017.",
            SAMPLE_EVIDENCE,
        )

    redis_client.set.assert_not_called()

ACADEMIC_EVIDENCE = [
    {
        "source": "academic",
        "title": "Research on University Development",
        "url": "https://openalex.org/W123456",
        "doi": "https://doi.org/10.1234/example",
        "year": 2025,
        "cited_by_count": 12,
        "text": "The university was established in 2017.",
    }
]


@patch("services.agent_service.verification.get_redis")
@patch("services.agent_service.verification.generate")
def test_academic_evidence_verification(mock_generate, mock_get_redis):
    redis_client = MagicMock()
    redis_client.__enter__.return_value = redis_client
    redis_client.get.return_value = None
    mock_get_redis.return_value = redis_client

    mock_generate.return_value = json.dumps({
        "verdict": "supported",
        "explanation": "The academic abstract supports the claim.",
        "confidence": 0.94,
    })

    result = verify_with_evidence(
        "The university was established in 2017.",
        ACADEMIC_EVIDENCE,
    )

    assert result["verdict"] == "supported"
    assert result["evidence"] == ACADEMIC_EVIDENCE

    prompt = mock_generate.call_args.kwargs["messages"][1]["content"]

    assert "Academic publication (OpenAlex)" in prompt
    assert "Research on University Development" in prompt
    assert "https://openalex.org/W123456" in prompt
    assert "The university was established in 2017." in prompt


@pytest.mark.parametrize(
    "url",
    [
        "",
        None,
        123,
        "https://example.com/paper",
        "http://openalex.org/W123",
    ],
)
def test_invalid_academic_evidence_url(url):
    evidence = [{
        **ACADEMIC_EVIDENCE[0],
        "url": url,
    }]

    with pytest.raises(RuntimeError, match="invalid OpenAlex URL"):
        verify_with_evidence("Test claim", evidence)


@pytest.mark.parametrize(
    "title",
    ["", "   ", None, 123],
)
def test_invalid_academic_evidence_title(title):
    evidence = [{
        **ACADEMIC_EVIDENCE[0],
        "title": title,
    }]

    with pytest.raises(RuntimeError, match="invalid title"):
        verify_with_evidence("Test claim", evidence)


def test_unsupported_evidence_source_is_rejected():
    evidence = [{
        "source": "unknown",
        "text": "Some evidence.",
    }]

    with pytest.raises(RuntimeError, match="unsupported source"):
        verify_with_evidence("Test claim", evidence)


@patch("services.agent_service.verification.get_redis")
@patch("services.agent_service.verification.generate")
def test_mixed_document_web_and_academic_evidence(
    mock_generate,
    mock_get_redis,
):
    redis_client = MagicMock()
    redis_client.__enter__.return_value = redis_client
    redis_client.get.return_value = None
    mock_get_redis.return_value = redis_client

    evidence = SAMPLE_EVIDENCE + WEB_EVIDENCE + ACADEMIC_EVIDENCE

    mock_generate.return_value = json.dumps({
        "verdict": "supported",
        "explanation": "All three evidence sources support the claim.",
        "confidence": 0.96,
    })

    result = verify_with_evidence(
        "The university was established in 2017.",
        evidence,
    )

    assert result["verdict"] == "supported"
    assert result["evidence"] == evidence

    prompt = mock_generate.call_args.kwargs["messages"][1]["content"]

    assert "doc-123" in prompt
    assert "https://example.com/history" in prompt
    assert "https://openalex.org/W123456" in prompt
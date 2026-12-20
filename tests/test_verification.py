
import json
from unittest.mock import patch

import pytest

from services.agent_service.verification import verify_claim


SAMPLE_EVIDENCE = [
    {
        "score": 0.89,
        "document_id": "doc-123",
        "page": 3,
        "chunk_index": 1,
        "text": "The university was established in 2017.",
    }
]


@patch("services.agent_service.verification.generate")
@patch("services.agent_service.verification.retrieve_evidence")
def test_successful_verification(mock_retrieval, mock_generate):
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
    with pytest.raises(ValueError):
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


@patch("services.agent_service.verification.generate")
def test_web_evidence_verification(mock_generate):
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

@patch("services.agent_service.verification.generate")
def test_mixed_document_and_web_evidence(mock_generate):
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
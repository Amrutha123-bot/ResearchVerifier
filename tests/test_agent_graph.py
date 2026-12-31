from unittest.mock import patch
from services.agent_service.graph import agent_graph

import pytest
def test_agent_graph():
    evidence = [{
        "document_id": "doc-1",
        "page": 1,
        "chunk_index": 0,
        "rerank_score": 8.3,
        "text": "The library opens at 9 AM."
    }]

    result = {
        "verdict": "supported",
        "explanation": "Evidence confirms the claim.",
        "confidence": 0.95
    }

    with patch(
        "services.agent_service.nodes.retrieve_evidence",
        return_value=evidence
    ), patch(
        "services.agent_service.nodes.verify_with_evidence",
        return_value=result
    ):
        output = agent_graph.invoke({
            "claim": "The library opens at 9 AM."
        })

    assert output["evidence"] == evidence
    assert output["verdict"] == "supported"
    assert output["confidence"] == 0.95


def test_web_search_fallback():
    web_evidence = [{
        "source": "web",
        "title": "Library hours",
        "url": "https://example.com",
        "text": "The library opens at 9 AM.",
        "score": 0.9
    }]

    results = [
        {
            "verdict": "not_enough_info",
            "explanation": "No evidence.",
            "confidence": 0.1
        },
        {
            "verdict": "supported",
            "explanation": "Web evidence confirms the claim.",
            "confidence": 0.95
        }
    ]

    with patch(
        "services.agent_service.nodes.retrieve_evidence",
        return_value=[]
    ), patch(
        "services.agent_service.nodes.web_search",
        return_value=web_evidence
    ) as mock_search, patch(
        "services.agent_service.nodes.verify_with_evidence",
        side_effect=results
    ):
        output = agent_graph.invoke({
            "claim": "The library opens at 9 AM."
        })

    assert output["verdict"] == "supported"
    assert output["evidence"] == web_evidence
    assert output["web_search_used"] is True
    assert output["limited_evidence"] is False
    mock_search.assert_called_once()

def test_web_search_only_once():
    result = {
        "verdict": "not_enough_info",
        "explanation": "Insufficient evidence.",
        "confidence": 0.1
    }

    with patch(
        "services.agent_service.nodes.retrieve_evidence",
        return_value=[]
    ), patch(
        "services.agent_service.nodes.web_search",
        return_value=[]
    ) as mock_search, patch(
        "services.agent_service.nodes.verify_with_evidence",
        return_value=result
    ) as mock_verify:
        output = agent_graph.invoke({
            "claim": "An unknown historical claim."
        })

    assert output["verdict"] == "not_enough_info"
    assert output["web_search_used"] is False
    assert output["limited_evidence"] is True
    mock_search.assert_called_once()
    assert mock_verify.call_count == 2

def test_web_search_exception_preserves_document_evidence():

    evidence = [{
        "document_id": "doc-1",
        "page": 2,
        "chunk_index": 0,
        "rerank_score": 8.3,
        "text": "The university was established in 2020."
    }]

    result = {
        "verdict": "not_enough_info",
        "explanation": "Document evidence is insufficient.",
        "confidence": 0.2
    }

    with patch(
        "services.agent_service.nodes.retrieve_evidence",
        return_value=evidence
    ), patch(
        "services.agent_service.nodes.web_search",
        side_effect=RuntimeError("Tavily unavailable")
    ) as mock_search, patch(
        "services.agent_service.nodes.verify_with_evidence",
        return_value=result
    ):
        output = agent_graph.invoke({
            "claim": "The university was established in 2020."
        })

    assert output["evidence"] == evidence
    assert output["verdict"] == "not_enough_info"
    assert output["web_search_attempted"] is True
    assert output["web_search_used"] is False
    assert output["limited_evidence"] is True
    assert "web evidence was unavailable" in output["explanation"].lower()
    mock_search.assert_called_once()


def test_document_only_does_not_use_web_search():
    evidence = [{
        "document_id": "doc-1",
        "page": 1,
        "chunk_index": 0,
        "rerank_score": 8.3,
        "text": "Document evidence."
    }]

    result = {
        "verdict": "not_enough_info",
        "explanation": "Insufficient document evidence.",
        "confidence": 0.2
    }

    with patch(
        "services.agent_service.nodes.retrieve_evidence",
        return_value=evidence
    ) as mock_retrieve, patch(
        "services.agent_service.nodes.web_search"
    ) as mock_search, patch(
        "services.agent_service.nodes.verify_with_evidence",
        return_value=result
    ):
        output = agent_graph.invoke({
            "claim": "Test claim",
            "selected_sources": ["document"]
        })

    mock_retrieve.assert_called_once()
    mock_search.assert_not_called()
    assert output["verdict"] == "not_enough_info"


def test_web_only_skips_document_retrieval():
    web_evidence = [{
        "source": "web",
        "title": "Test source",
        "url": "https://example.com",
        "text": "Web evidence.",
        "score": 0.9
    }]

    result = {
        "verdict": "supported",
        "explanation": "Web evidence confirms the claim.",
        "confidence": 0.95
    }

    with patch(
        "services.agent_service.nodes.retrieve_evidence"
    ) as mock_retrieve, patch(
        "services.agent_service.nodes.web_search",
        return_value=web_evidence
    ) as mock_search, patch(
        "services.agent_service.nodes.verify_with_evidence",
        return_value=result
    ):
        output = agent_graph.invoke({
            "claim": "Test claim",
            "selected_sources": ["web"]
        })

    mock_retrieve.assert_not_called()
    mock_search.assert_called_once()
    assert output["evidence"] == web_evidence
    assert output["verdict"] == "supported"


def test_academic_source_is_supported():
    academic_evidence = [{
        "source": "academic",
        "title": "Test publication",
        "url": "https://openalex.org/W123",
        "text": "Test abstract evidence."
    }]
    result = {
        "verdict": "supported",
        "explanation": "Academic evidence supports the claim.",
        "confidence": 0.95
    }

    with patch(
        "services.agent_service.nodes.academic_search",
        return_value=academic_evidence
    ) as mock_academic, patch(
        "services.agent_service.nodes.retrieve_evidence"
    ) as mock_retrieve, patch(
        "services.agent_service.nodes.verify_with_evidence",
        return_value=result
    ):
        output = agent_graph.invoke({
            "claim": "Test claim",
            "selected_sources": ["academic"]
        })

    mock_academic.assert_called_once()
    mock_retrieve.assert_not_called()
    assert output["evidence"] == academic_evidence
    assert output["verdict"] == "supported"
def test_academic_search_exception_marks_limited_evidence():
    document_evidence = [{
        "document_id": "doc-1",
        "page": 1,
        "chunk_index": 0,
        "rerank_score": 8.3,
        "text": "Document evidence."
    }]
    result = {
        "verdict": "supported",
        "explanation": "Document evidence supports the claim.",
        "confidence": 0.9
    }

    with patch(
        "services.agent_service.nodes.academic_search",
        side_effect=RuntimeError("OpenAlex unavailable")
    ) as mock_academic, patch(
        "services.agent_service.nodes.retrieve_evidence",
        return_value=document_evidence
    ) as mock_retrieve, patch(
        "services.agent_service.nodes.verify_with_evidence",
        return_value=result
    ):
        output = agent_graph.invoke({
            "claim": "Test claim",
            "selected_sources": ["academic", "document"]
        })

    mock_academic.assert_called_once()
    mock_retrieve.assert_called_once()
    assert output["evidence"] == document_evidence
    assert output["verdict"] == "supported"
    assert output["academic_search_attempted"] is True
    assert output["academic_search_used"] is False
    assert output["limited_evidence"] is True
    assert "academic evidence was unavailable" in output["explanation"].lower()

def test_academic_and_document_sources_are_combined():
    academic_evidence = [{
        "source": "academic",
        "title": "Research publication",
        "url": "https://openalex.org/W123",
        "text": "Academic abstract evidence."
    }]
    document_evidence = [{
        "document_id": "doc-1",
        "page": 1,
        "chunk_index": 0,
        "rerank_score": 8.3,
        "text": "Document evidence."
    }]
    combined = academic_evidence + document_evidence
    result = {
        "verdict": "supported",
        "explanation": "Both sources support the claim.",
        "confidence": 0.95
    }

    with patch(
        "services.agent_service.nodes.academic_search",
        return_value=academic_evidence
    ) as mock_academic, patch(
        "services.agent_service.nodes.retrieve_evidence",
        return_value=document_evidence
    ) as mock_retrieve, patch(
        "services.agent_service.nodes.verify_with_evidence",
        return_value=result
    ) as mock_verify:
        output = agent_graph.invoke({
            "claim": "Test claim",
            "selected_sources": ["academic", "document"]
        })

    mock_academic.assert_called_once()
    mock_retrieve.assert_called_once()
    mock_verify.assert_called_once_with(
        claim="Test claim",
        evidence=combined
    )
    assert output["evidence"] == combined
    assert output["verdict"] == "supported"


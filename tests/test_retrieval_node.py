from unittest.mock import patch

from services.agent_service.nodes import retrieve_node


def test_retrieve_node_filters_irrelevant_document_evidence():
    state = {
        "claim": "The Earth orbits the Sun.",
        "evidence": [{
            "source": "web",
            "url": "https://example.com",
            "text": "Existing web evidence.",
        }],
    }

    document_results = [
        {"source": "document", "text": "Earth orbits the Sun.", "rerank_score": 8.3},
        {"source": "document", "text": "Page 42", "rerank_score": -8.3},
    ]

    with patch(
        "services.agent_service.nodes.retrieve_evidence",
        return_value=document_results,
    ):
        result = retrieve_node(state)

    assert result["evidence"][0] == state["evidence"][0]
    assert [item["text"] for item in result["evidence"][1:]] == [
        "Earth orbits the Sun."
    ]

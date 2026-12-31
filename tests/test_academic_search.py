from services.agent_service.academic_search import (
    normalize_openalex_results,
    reconstruct_abstract,
)


def test_reconstruct_abstract():
    inverted_index = {
        "Retrieval": [0],
        "augmented": [1],
        "generation": [2],
        "improves": [3],
        "accuracy": [4],
    }

    assert reconstruct_abstract(inverted_index) == (
        "Retrieval augmented generation improves accuracy"
    )


def test_reconstruct_abstract_handles_missing_data():
    assert reconstruct_abstract(None) == ""
    assert reconstruct_abstract([]) == ""
    assert reconstruct_abstract({}) == ""


def test_normalize_openalex_results_keeps_abstract_evidence():
    results = [
        {
            "id": "https://openalex.org/W123",
            "display_name": "Research paper",
            "doi": "https://doi.org/10.1234/example",
            "publication_year": 2025,
            "cited_by_count": 10,
            "abstract_inverted_index": {
                "Evidence": [0],
                "matters": [1],
            },
        }
    ]

    evidence = normalize_openalex_results(results)

    assert len(evidence) == 1
    assert evidence[0]["source"] == "academic"
    assert evidence[0]["title"] == "Research paper"
    assert evidence[0]["url"] == "https://openalex.org/W123"
    assert evidence[0]["text"] == "Evidence matters"


def test_normalize_openalex_results_rejects_metadata_only_records():
    results = [
        {
            "id": "https://openalex.org/W123",
            "display_name": "Metadata-only paper",
            "publication_year": 2025,
            "abstract_inverted_index": None,
        }
    ]

    assert normalize_openalex_results(results) == []


def test_normalize_openalex_results_rejects_invalid_work_urls():
    results = [
        {
            "id": "http://example.com/paper",
            "display_name": "Invalid source",
            "abstract_inverted_index": {
                "Some": [0],
                "text": [1],
            },
        }
    ]

    assert normalize_openalex_results(results) == []
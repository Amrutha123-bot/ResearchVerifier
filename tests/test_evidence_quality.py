from services.agent_service.evidence_quality import (
    classify_source_quality,
    normalize_http_url,
    prepare_evidence,
)


def test_normalize_http_url():
    assert normalize_http_url(
        "HTTPS://Example.COM:443/path#section"
    ) == "https://example.com/path"


def test_reject_invalid_urls():
    assert normalize_http_url("javascript:alert(1)") is None
    assert normalize_http_url("not-a-url") is None
    assert normalize_http_url("https://user:pass@example.com") is None


def test_classify_web_source():
    assert classify_source_quality({
        "source": "web",
        "url": "https://agency.gov/report",
    }) == "government_domain"


def test_document_source_without_explicit_source():
    evidence = [{
        "document_id": "doc-1",
        "page": 1,
        "chunk_index": 0,
        "text": "Relevant document evidence.",
    }]

    result = prepare_evidence(evidence)

    assert result == evidence
    assert "source" not in result[0]


def test_web_evidence_is_deduplicated_without_modifying_original():
    evidence = [
        {
            "source": "web",
            "url": "https://Example.com/report#first",
            "text": "First result.",
        },
        {
            "source": "web",
            "url": "https://example.com/report#second",
            "text": "Duplicate result.",
        },
    ]

    result = prepare_evidence(evidence)

    assert len(result) == 1
    assert result[0] == evidence[0]
    assert result[0]["url"] == "https://Example.com/report#first"


def test_invalid_web_evidence_is_rejected():
    evidence = [{
        "source": "web",
        "url": "javascript:alert(1)",
        "text": "Invalid source.",
    }]

    assert prepare_evidence(evidence) == []


def test_academic_evidence_requires_openalex_url_and_title():
    evidence = [
        {
            "source": "academic",
            "url": "https://openalex.org/W123",
            "title": "Valid paper",
            "text": "Abstract text.",
        },
        {
            "source": "academic",
            "url": "https://example.com/paper",
            "title": "Invalid host",
            "text": "Abstract text.",
        },
        {
            "source": "academic",
            "url": "https://openalex.org/W456",
            "title": "",
            "text": "Missing title.",
        },
    ]

    result = prepare_evidence(evidence)

    assert len(result) == 1
    assert result[0]["title"] == "Valid paper"


def test_empty_and_unknown_evidence_is_rejected():
    evidence = [
        {"source": "web", "url": "https://example.com", "text": "   "},
        {"source": "unknown", "text": "Unsupported source."},
    ]

    assert prepare_evidence(evidence) == []

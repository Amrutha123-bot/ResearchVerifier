"""Evidence validation, deduplication, and transparent quality signals."""

from urllib.parse import urlsplit, urlunsplit


def normalize_http_url(value: object) -> str | None:
    """Return a normalized HTTP(S) URL, or None if it is invalid."""

    if not isinstance(value, str) or not value.strip():
        return None

    try:
        parsed = urlsplit(value.strip())

        if parsed.scheme.lower() not in {"http", "https"}:
            return None

        if not parsed.hostname or parsed.username or parsed.password:
            return None

        # Accessing port validates malformed port values.
        _ = parsed.port

        hostname = parsed.hostname.lower()

        if not hostname or any(char.isspace() for char in hostname):
            return None

        netloc = hostname

        if parsed.port is not None:
            default_port = (
                parsed.scheme.lower() == "http" and parsed.port == 80
            ) or (
                parsed.scheme.lower() == "https" and parsed.port == 443
            )

            if not default_port:
                netloc = f"{hostname}:{parsed.port}"

        path = parsed.path or "/"

        return urlunsplit((
            parsed.scheme.lower(),
            netloc,
            path,
            parsed.query,
            "",  # Fragments do not identify different resources.
        ))

    except (ValueError, TypeError):
        return None


def classify_source_quality(evidence: dict) -> str:
    """Assign a conservative source-quality signal, not a credibility verdict."""

    source = evidence.get("source")

    if source == "academic":
        if evidence.get("doi") or evidence.get("cited_by_count", 0):
            return "scholarly_metadata"
        return "scholarly"

    if source == "document":
        return "provided_document"

    if source == "web":
        url = normalize_http_url(evidence.get("url"))

        if not url:
            return "unclassified"

        hostname = urlsplit(url).hostname or ""

        # These are source categories, not automatic credibility guarantees.
        if hostname.endswith(".gov") or ".gov." in hostname:
            return "government_domain"

        if hostname.endswith(".edu") or ".edu." in hostname:
            return "educational_domain"

        return "general_web"

    return "unclassified"


def prepare_evidence(evidence: list[dict]) -> list[dict]:
    """Validate and deduplicate evidence while preserving original data."""

    prepared = []
    seen_urls = set()

    for item in evidence:
        if not isinstance(item, dict):
            continue

        text = item.get("text")

        if not isinstance(text, str) or not text.strip():
            continue

        source = item.get("source")

        if source is None and all(
            key in item for key in ("document_id", "page", "chunk_index")
        ):
            source = "document"

        if source == "web":
            normalized_url = normalize_http_url(item.get("url"))

            if not normalized_url:
                continue

            dedupe_key = (source, normalized_url)

        elif source == "academic":
            normalized_url = normalize_http_url(item.get("url"))

            if (
                not normalized_url
                or urlsplit(normalized_url).hostname != "openalex.org"
                or not item.get("title")
            ):
                continue

            dedupe_key = (source, normalized_url)

        elif source == "document":
            dedupe_key = None

        else:
            continue

        if dedupe_key is not None:
            if dedupe_key in seen_urls:
                continue

            seen_urls.add(dedupe_key)

        # Preserve the original evidence dictionary exactly.
        prepared.append(item)

    return prepared
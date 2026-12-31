import hashlib
import json
import logging
import os

import requests
from dotenv import load_dotenv
from redis.exceptions import RedisError

from common.config import OPENALEX_CACHE_TTL
from common.redis_client import get_redis


load_dotenv()

logger = logging.getLogger(__name__)

OPENALEX_API_URL = "https://api.openalex.org/works"
OPENALEX_TIMEOUT = 20

OPENALEX_SELECT = (
    "id,doi,display_name,publication_year,"
    "cited_by_count,abstract_inverted_index"
)


def build_openalex_cache_key(query: str, limit: int) -> str:
    """Build a deterministic cache key for an OpenAlex search."""

    cache_data = json.dumps(
        {
            "query": query.strip(),
            "limit": limit,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )

    digest = hashlib.sha256(
        cache_data.encode("utf-8")
    ).hexdigest()

    return f"openalex:v1:{digest}"


def get_cached_academic_search(
    cache_key: str,
) -> list[dict] | None:
    """Return valid cached academic evidence, or None."""

    try:
        with get_redis() as client:
            cached = client.get(cache_key)

        if cached is None:
            return None

        evidence = json.loads(cached)

        if not isinstance(evidence, list):
            logger.warning("Invalid OpenAlex cache format")
            return None

        if not all(isinstance(item, dict) for item in evidence):
            logger.warning("Invalid OpenAlex cached evidence")
            return None

        return evidence

    except (RedisError, ValueError, TypeError) as exc:
        logger.warning("OpenAlex cache read failed: %s", exc)
        return None


def cache_academic_results(
    cache_key: str,
    evidence: list[dict],
) -> None:
    """Cache normalized academic evidence."""

    try:
        with get_redis() as client:
            client.set(
                cache_key,
                json.dumps(evidence, ensure_ascii=False),
                ex=OPENALEX_CACHE_TTL,
            )

    except RedisError as exc:
        logger.warning("OpenAlex cache write failed: %s", exc)


def reconstruct_abstract(
    inverted_index: dict | None,
) -> str:
    """Reconstruct an abstract from OpenAlex's inverted index."""

    if not isinstance(inverted_index, dict):
        return ""

    positioned_words = []

    try:
        for word, positions in inverted_index.items():
            if not isinstance(word, str) or not isinstance(positions, list):
                continue

            for position in positions:
                if isinstance(position, int) and position >= 0:
                    positioned_words.append((position, word))

        positioned_words.sort(key=lambda item: item[0])

        return " ".join(
            word for _, word in positioned_words
        ).strip()

    except (TypeError, ValueError):
        logger.warning("Could not reconstruct OpenAlex abstract")
        return ""


def normalize_openalex_results(
    results: list[dict],
) -> list[dict]:
    """Convert OpenAlex works into usable academic evidence."""

    evidence = []

    for work in results:
        if not isinstance(work, dict):
            continue

        abstract = reconstruct_abstract(
            work.get("abstract_inverted_index")
        )

        # Metadata-only records are not verdict evidence.
        if not abstract:
            continue

        work_url = work.get("id", "")

        if not isinstance(work_url, str) or not work_url.startswith(
            "https://openalex.org/"
        ):
            continue

        evidence.append(
            {
                "source": "academic",
                "title": work.get("display_name") or "",
                "url": work_url,
                "doi": work.get("doi"),
                "year": work.get("publication_year"),
                "cited_by_count": work.get("cited_by_count"),
                "text": abstract,
            }
        )

    return evidence


def academic_search(
    query: str,
    limit: int = 5,
) -> list[dict]:
    """Search OpenAlex for academic evidence with Redis caching."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Academic search query must not be empty")

    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        raise ValueError("Academic search limit must be a positive integer")

    limit = min(limit, 10)

    cache_key = build_openalex_cache_key(
        query=query,
        limit=limit,
    )

    cached_evidence = get_cached_academic_search(cache_key)

    if cached_evidence is not None:
        return cached_evidence

    api_key = os.getenv("OPENALEX_API_KEY")
    if not api_key:
        raise ValueError("OPENALEX_API_KEY is missing")

    response = requests.get(
        OPENALEX_API_URL,
        params={
            "search": query.strip(),
            "per_page": limit,
            "select": OPENALEX_SELECT,
            "api_key": api_key,
        },
        timeout=OPENALEX_TIMEOUT,
    )

    response.raise_for_status()

    data = response.json()

    if not isinstance(data, dict):
        raise ValueError("Invalid OpenAlex API response")

    results = data.get("results", [])

    if not isinstance(results, list):
        raise ValueError("Invalid OpenAlex results format")

    evidence = normalize_openalex_results(results)
    cache_academic_results(cache_key, evidence)

    return evidence
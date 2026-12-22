import hashlib
import json
import logging
import os
from urllib.parse import urlparse

from dotenv import load_dotenv
from redis.exceptions import RedisError
from tavily import TavilyClient

from common.config import TAVILY_CACHE_TTL
from common.redis_client import get_redis


load_dotenv()

logger = logging.getLogger(__name__)

SEARCH_DEPTH = "basic"

BLOCKED_DOMAINS = {
    "instagram.com",
    "facebook.com",
    "tiktok.com",
    "x.com",
    "twitter.com",
}


def build_tavily_cache_key(
    query: str,
    limit: int,
    search_depth: str = SEARCH_DEPTH,
) -> str:
    """Build a deterministic cache key for a Tavily search."""

    cache_data = json.dumps(
        {
            "query": query.strip(),
            "limit": limit,
            "search_depth": search_depth,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )

    digest = hashlib.sha256(
        cache_data.encode("utf-8")
    ).hexdigest()

    return f"tavily:v1:{digest}"


def get_cached_search(cache_key: str) -> list[dict] | None:
    """Return valid cached evidence, or None if the cache cannot be used."""

    try:
        with get_redis() as client:
            cached = client.get(cache_key)

        if cached is None:
            return None

        evidence = json.loads(cached)

        if not isinstance(evidence, list):
            logger.warning("Invalid Tavily cache format")
            return None

        if not all(isinstance(item, dict) for item in evidence):
            logger.warning("Invalid evidence in Tavily cache")
            return None

        return evidence

    except (RedisError, ValueError, TypeError) as exc:
        logger.warning("Tavily cache read failed: %s", exc)
        return None


def cache_search_results(
    cache_key: str,
    evidence: list[dict],
) -> None:
    """Store filtered Tavily evidence in Redis."""

    try:
        with get_redis() as client:
            client.set(
                cache_key,
                json.dumps(evidence, ensure_ascii=False),
                ex=TAVILY_CACHE_TTL,
            )

    except RedisError as exc:
        logger.warning("Tavily cache write failed: %s", exc)


def filter_search_results(results: list[dict]) -> list[dict]:
    """Normalize Tavily results and exclude blocked social-media domains."""

    evidence = []

    for result in results:
        url = result.get("url", "")
        domain = (urlparse(url).hostname or "").lower()

        if any(
            domain == blocked or domain.endswith("." + blocked)
            for blocked in BLOCKED_DOMAINS
        ):
            continue

        evidence.append(
            {
                "source": "web",
                "title": result.get("title", ""),
                "url": url,
                "text": result.get("content", ""),
                "score": result.get("score", 0),
            }
        )

    return evidence


def web_search(query: str, limit: int = 5) -> list[dict]:
    """Search the web through Tavily, using Redis to cache filtered evidence."""

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise ValueError("TAVILY_API_KEY is missing")

    cache_key = build_tavily_cache_key(
        query=query,
        limit=limit,
        search_depth=SEARCH_DEPTH,
    )

    cached_evidence = get_cached_search(cache_key)

    if cached_evidence is not None:
        return cached_evidence

    client = TavilyClient(api_key=api_key)

    response = client.search(
        query=query,
        max_results=limit,
        search_depth=SEARCH_DEPTH,
    )

    evidence = filter_search_results(
        response.get("results", [])
    )

    cache_search_results(cache_key, evidence)

    return evidence
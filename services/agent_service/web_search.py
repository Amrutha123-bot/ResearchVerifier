import os
from urllib.parse import urlparse
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

BLOCKED_DOMAINS = {
    "instagram.com",
    "facebook.com",
    "tiktok.com",
    "x.com",
    "twitter.com"
}


def web_search(query: str, limit: int = 5) -> list[dict]:
    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise ValueError("TAVILY_API_KEY is missing")

    client = TavilyClient(api_key=api_key)

    response = client.search(
        query=query,
        max_results=limit,
        search_depth="basic"
    )

    evidence = []

    for result in response.get("results", []):
        url = result.get("url", "")
        domain = urlparse(url).hostname or ""

        if any(
            domain == blocked or domain.endswith("." + blocked)
            for blocked in BLOCKED_DOMAINS
        ):
            continue

        evidence.append({
            "source": "web",
            "title": result.get("title", ""),
            "url": url,
            "text": result.get("content", ""),
            "score": result.get("score", 0)
        })

    return evidence
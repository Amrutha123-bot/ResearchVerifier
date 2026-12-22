
import json
import os
import sys
import uuid
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from common.config import TAVILY_CACHE_TTL
from common.redis_client import get_redis
from services.agent_service.web_search import (
    build_tavily_cache_key,
    web_search,
)


def main():
    redis_client = get_redis()

    try:
        redis_client.ping()
        print("Redis connection: OK")

        query = f"REAL-REDIS-TEST-{uuid.uuid4().hex}"
        cache_key = build_tavily_cache_key(query, 5)

        mock_response = {
            "results": [
                {
                    "title": "Valid Research",
                    "url": "https://example.com/research",
                    "content": "Verified test evidence",
                    "score": 0.95,
                },
                {
                    "title": "Blocked Social Result",
                    "url": "https://www.instagram.com/test",
                    "content": "This must not be cached",
                    "score": 0.99,
                },
            ]
        }

        with patch.dict(
            os.environ,
            {"TAVILY_API_KEY": "test-key"},
        ):
            with patch(
                "services.agent_service.web_search.TavilyClient"
            ) as mock_tavily:

                mock_tavily.return_value.search.return_value = (
                    mock_response
                )

                print("\nFirst search...")
                first_result = web_search(query)

                assert len(first_result) == 1
                assert first_result[0]["url"] == (
                    "https://example.com/research"
                )

                print("First search: PASS")
                print("Tavily calls:", mock_tavily.return_value.search.call_count)

                print("\nChecking Redis storage...")
                cached_value = redis_client.get(cache_key)

                assert cached_value is not None

                cached_evidence = json.loads(cached_value)

                assert cached_evidence == first_result
                assert all(
                    "instagram.com" not in item["url"]
                    for item in cached_evidence
                )

                ttl = redis_client.ttl(cache_key)

                assert 0 < ttl <= TAVILY_CACHE_TTL

                print("Filtered evidence stored: PASS")
                print("Redis TTL:", ttl, "seconds")

                print("\nSecond identical search...")
                second_result = web_search(query)

                assert second_result == first_result
                assert mock_tavily.return_value.search.call_count == 1

                print("Second search: PASS")
                print("Tavily was not called again: PASS")

        print("\nREAL REDIS TAVILY CACHE: PASS")

    finally:
        redis_client.delete(cache_key)
        redis_client.close()


if __name__ == "__main__":
    main()

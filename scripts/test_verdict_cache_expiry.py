import sys
import time
import uuid
from pathlib import Path

# Add the project root to Python's module search path.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from unittest.mock import patch
from common.redis_client import get_redis
from unittest.mock import patch

from common.redis_client import get_redis
from services.agent_service.verification import cache_verdict
from services.agent_service.verification import cache_verdict


TEST_TTL = 5

SAMPLE_RESULT = {
    "verdict": "supported",
    "explanation": "The evidence supports the claim.",
    "confidence": 0.95,
    "evidence": [
        {
            "source": "web",
            "title": "Test source",
            "text": "This is test evidence.",
            "url": "https://example.com/test",
        }
    ],
}


def main():
    """Verify that Redis expires a cached verdict."""

    redis_client = get_redis()
    cache_key = f"test:verdict-expiry:{uuid.uuid4().hex}"

    try:
        redis_client.ping()
        print("Redis connection: OK")

        # Use a short TTL for this integration test.
        with patch(
            "services.agent_service.verification.VERDICT_CACHE_TTL",
            TEST_TTL,
        ):
            cache_verdict(cache_key, SAMPLE_RESULT)

        remaining_ttl = redis_client.ttl(cache_key)

        assert remaining_ttl > 0, (
            f"Expected a positive TTL, got {remaining_ttl}"
        )

        print(f"Verdict stored. Redis TTL: {remaining_ttl} seconds")

        time.sleep(TEST_TTL + 1)

        cached_value = redis_client.get(cache_key)

        assert cached_value is None, (
            "Verdict key still exists after its TTL expired."
        )

        print("Verdict key expired successfully.")
        print("REAL REDIS VERDICT CACHE EXPIRY: PASS")

    finally:
        redis_client.delete(cache_key)
        redis_client.close()


if __name__ == "__main__":
    main()

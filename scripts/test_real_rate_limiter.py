from common.rate_limiter import check_rate_limit
from common.redis_client import get_redis


TEST_IP = "rate-limiter-validation-001"

redis_client = get_redis()
redis_key = f"rate_limit:{TEST_IP}"

try:
    redis_client.delete(redis_key)

    print("Testing first 10 requests...")

    for request_number in range(1, 11):
        allowed = check_rate_limit(TEST_IP)

        assert allowed is True, (
            f"Request {request_number} should be allowed"
        )

    print("PASS: First 10 requests allowed")

    print("Testing 11th request...")

    allowed = check_rate_limit(TEST_IP)

    assert allowed is False

    print("PASS: 11th request blocked")

    ttl = redis_client.ttl(redis_key)

    print(f"Remaining TTL: {ttl} seconds")

    assert 0 < ttl <= 60

    print("PASS: Redis expiry configured")

finally:
    redis_client.delete(redis_key)
    print("Temporary test key cleaned up")
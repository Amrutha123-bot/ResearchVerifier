
from concurrent.futures import ThreadPoolExecutor
from common.rate_limiter import check_rate_limit
from common.redis_client import get_redis


TEST_IP = "rate-limiter-concurrency-001"
TOTAL_REQUESTS = 50
MAX_WORKERS = 20


def send_request(_):
    return check_rate_limit(TEST_IP)


def main():
    redis_client = get_redis()
    redis_key = f"rate_limit:{TEST_IP}"

    try:
        # Start with a clean counter.
        redis_client.delete(redis_key)

        print(f"Sending {TOTAL_REQUESTS} simultaneous requests...")
        print(f"Worker threads: {MAX_WORKERS}")

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            results = list(
                executor.map(send_request, range(TOTAL_REQUESTS))
            )

        allowed = sum(results)
        blocked = TOTAL_REQUESTS - allowed
        final_count = redis_client.get(redis_key)

        print("\n--- Concurrency Test Results ---")
        print(f"Total requests: {TOTAL_REQUESTS}")
        print(f"Allowed requests: {allowed}")
        print(f"Blocked requests: {blocked}")
        print(f"Redis counter: {final_count}")

        assert allowed == 10, f"Expected 10 allowed, got {allowed}"
        assert blocked == 40, f"Expected 40 blocked, got {blocked}"
        assert int(final_count) == TOTAL_REQUESTS

        print("\nPASS: All 50 requests counted correctly.")
        print("PASS: Exactly 10 requests allowed.")
        print("PASS: Exactly 40 requests blocked.")

    finally:
        redis_client.delete(redis_key)
        print("Temporary Redis key cleaned up.")


if __name__ == "__main__":
    main()

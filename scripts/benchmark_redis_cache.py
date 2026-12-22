import json
import statistics
import sys
import time
import uuid
from pathlib import Path
from unittest.mock import patch

# Add the project root to Python's module search path.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from common.redis_client import get_redis
from services.agent_service.verification import (
    build_verdict_cache_key,
    verify_with_evidence,
)


# Benchmark configuration
BENCHMARK_ROUNDS = 5
ITERATIONS_PER_ROUND = 100

CLAIM = f"BENCHMARK-{uuid.uuid4().hex}: The university was established in 2017."

EVIDENCE = [
    {
        "source": "web",
        "title": "University official website",
        "text": "The university was established in 2017.",
        "url": "https://example.com/university",
    }
]

MOCK_LLM_RESPONSE = json.dumps({
    "verdict": "supported",
    "explanation": "The evidence supports the claim.",
    "confidence": 0.95,
})


def measure_latency(operation, iterations):
    """Measure execution time for repeated operations."""

    latencies = []

    for _ in range(iterations):
        start = time.perf_counter()

        operation()

        elapsed = time.perf_counter() - start
        latencies.append(elapsed * 1000)  # Convert seconds to milliseconds

    return latencies

def print_latency_stats(name, latencies):
    """Print latency statistics in milliseconds."""

    if not latencies:
        raise ValueError("Cannot calculate statistics without measurements.")

    sorted_latencies = sorted(latencies)

    # Nearest-rank P95 percentile.
    p95_index = (95 * len(sorted_latencies) + 99) // 100 - 1
    p95 = sorted_latencies[p95_index]

    print(f"\n{name}")
    print("-" * 40)
    print(f"Iterations : {len(latencies)}")
    print(f"Mean       : {statistics.mean(latencies):.3f} ms")
    print(f"Median     : {statistics.median(latencies):.3f} ms")
    print(f"P95        : {p95:.3f} ms")
    print(f"Minimum    : {min(latencies):.3f} ms")
    print(f"Maximum    : {max(latencies):.3f} ms")


def benchmark_cold_cache(redis_client, iterations):
    """Measure one round of cache-miss verification latency."""

    cache_key = build_verdict_cache_key(CLAIM, EVIDENCE)
    latencies = []

    with patch(
        "services.agent_service.verification.generate",
        return_value=MOCK_LLM_RESPONSE,
    ) as mock_generate:

        for _ in range(iterations):
            # Clear cache outside the measured interval.
            redis_client.delete(cache_key)

            start = time.perf_counter()
            result = verify_with_evidence(CLAIM, EVIDENCE)
            elapsed = time.perf_counter() - start

            assert result["verdict"] == "supported"
            latencies.append(elapsed * 1000)

        assert mock_generate.call_count == iterations, (
            f"Expected {iterations} LLM calls, "
            f"got {mock_generate.call_count}"
        )

    return latencies


def benchmark_warm_cache(redis_client, iterations):
    """Measure one round of cache-hit verification latency."""

    cache_key = build_verdict_cache_key(CLAIM, EVIDENCE)
    latencies = []

    redis_client.delete(cache_key)

    with patch(
        "services.agent_service.verification.generate",
        return_value=MOCK_LLM_RESPONSE,
    ) as mock_generate:

        # Prime the cache. This operation is not measured.
        result = verify_with_evidence(CLAIM, EVIDENCE)
        assert result["verdict"] == "supported"
        assert mock_generate.call_count == 1

        # Measure only cache-hit operations.
        latencies = measure_latency(
            lambda: verify_with_evidence(CLAIM, EVIDENCE),
            iterations,
        )

        # No additional LLM calls should occur.
        assert mock_generate.call_count == 1, (
            "LLM was called during warm-cache measurements."
        )

    return latencies

def main():
    """Run alternating, multi-round Redis cache benchmarks."""

    redis_client = get_redis()

    all_cold_latencies = []
    all_warm_latencies = []

    try:
        redis_client.ping()
        print("Redis connection: OK")

        print("\nStarting Redis cache benchmark...")
        print(f"Rounds: {BENCHMARK_ROUNDS}")
        print(f"Iterations per round: {ITERATIONS_PER_ROUND}")
        print(
            "Total measurements per cache type: "
            f"{BENCHMARK_ROUNDS * ITERATIONS_PER_ROUND}"
        )

        for round_number in range(1, BENCHMARK_ROUNDS + 1):
            print(f"\n--- ROUND {round_number}/{BENCHMARK_ROUNDS} ---")

            if round_number % 2 == 1:
                # Odd rounds: cold first, then warm.
                cold = benchmark_cold_cache(
                    redis_client, ITERATIONS_PER_ROUND
                )
                warm = benchmark_warm_cache(
                    redis_client, ITERATIONS_PER_ROUND
                )
            else:
                # Even rounds: warm first, then cold.
                warm = benchmark_warm_cache(
                    redis_client, ITERATIONS_PER_ROUND
                )
                cold = benchmark_cold_cache(
                    redis_client, ITERATIONS_PER_ROUND
                )

            all_cold_latencies.extend(cold)
            all_warm_latencies.extend(warm)

        print("\n\nFINAL COMBINED RESULTS")
        print("=" * 40)

        print_latency_stats(
            "COLD CACHE (LLM mocked)",
            all_cold_latencies,
        )
        print_latency_stats(
            "WARM CACHE (LLM mocked)",
            all_warm_latencies,
        )

        cold_median = statistics.median(all_cold_latencies)
        warm_median = statistics.median(all_warm_latencies)

        if cold_median > 0:
            improvement = (
                (cold_median - warm_median) / cold_median
            ) * 100

            print("\nCACHE PERFORMANCE COMPARISON")
            print("-" * 40)
            print(f"Cold median: {cold_median:.3f} ms")
            print(f"Warm median: {warm_median:.3f} ms")
            print(f"Median latency reduction: {improvement:.2f}%")

    finally:
        try:
            cache_key = build_verdict_cache_key(CLAIM, EVIDENCE)
            redis_client.delete(cache_key)
        finally:
            redis_client.close()


if __name__ == "__main__":
    main()
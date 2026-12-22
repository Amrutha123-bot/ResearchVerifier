# Results

Record only numbers you measured, with the date and the settings used.

## Redis Rate Limiter Validation

Date: 2026-12-21

### Configuration

- Rate limit: 10 requests per client IP.
- Time window: 60 seconds.
- Redis expiry: 60 seconds.

### Real Redis Integration Test

- First 10 requests: allowed.
- 11th request: blocked.
- Redis TTL: 60 seconds.
- Result: PASS.

### Concurrent Request Test

- Total requests: 50.
- Worker threads: 20.
- Allowed requests: 10.
- Blocked requests: 40.
- Final Redis counter: 50.
- Result: PASS.

### Automated Test Suite

- Total tests passed: 320.
- Failed tests: 0.
- Errors: 0.
- Result: PASS.


## Redis Verdict Cache Performance Benchmark

Date: 2026-12-22

### Configuration

- Redis: Connected successfully.
- Cold cache iterations: 100.
- Warm cache iterations: 1000.
- LLM: Mocked.
- Cache expiry: 24 hours (default).

### Cold Cache Results

- Mean latency: 19.916 ms.
- Median latency: 13.758 ms.
- P95 latency: 39.251 ms.
- Minimum latency: 6.515 ms.
- Maximum latency: 117.524 ms.
- Mock LLM calls: 100.

### Warm Cache Results

- Mean latency: 7.915 ms.
- Median latency: 4.296 ms.
- P95 latency: 25.418 ms.
- Minimum latency: 2.625 ms.
- Maximum latency: 35.781 ms.
- Total mock LLM calls including cache priming: 1.

### Performance Comparison

- Median latency reduction: 68.78%.
- Approximate median speed improvement: 3.2x.
- Result: PASS.

### Limitations

- The benchmark uses a mocked LLM.
- Results measure local cache performance.
- Real LLM latency and production performance require
  separate validation.
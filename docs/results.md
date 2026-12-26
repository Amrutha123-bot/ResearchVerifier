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
## Day 9 - Worker Crash Recovery Validation

Date: 2026-12-26

### Configuration

- RabbitMQ manual acknowledgement enabled.
- Worker prefetch: 1.
- Retry delays: 10, 30 and 60 seconds.
- Document lease duration: 300 seconds.
- Dedicated lease recovery queue delay: 310 seconds.
- Isolated database: verifier_chaos.

### Automated Tests

- Ingestion worker tests: 10 passed.
- Full regression suite: 355 passed.
- Python compilation: PASS.

### Crash Recovery Experiment

- Worker process terminated after acquiring a document lease.
- RabbitMQ successfully redelivered the message.
- Active lease prevented duplicate processing.
- Expired test lease was reclaimed.
- Final document status: indexed.
- Processing attempts: 2.
- Result: PASS.

### Limitations

- Indexing was stubbed.
- Lease expiry was simulated.
- Real Qdrant indexing recovery remains unverified.
- Full end-to-end retry queue recovery remains unverified.
- Temporary RabbitMQ test queue was cleaned up; the isolated test document remains in verifier_chaos.
- Crash harness requires test document recreation before reuse.



### Crash Recovery Re-run

Date: 2026-12-27

- Application worker acquired the document lease.
- Worker process was forcibly terminated.
- RabbitMQ redelivered the unacknowledged message.
- Active lease prevented duplicate processing.
- Test lease expiry was simulated.
- Recovery processing completed successfully.
- Final document status: indexed.
- Processing attempts: 2.
- Result: PASS.

Additional limitations:
- PDF fixture was empty; indexing was stubbed by the chaos harness.
- Lease expiry was simulated rather than waiting for the full lease duration.
- This validates worker crash recovery and lease protection, not real Qdrant indexing recovery.
- The isolated test document remains in verifier_chaos.

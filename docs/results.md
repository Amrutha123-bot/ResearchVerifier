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

## Day 10 - Kafka Integration Validation

Date: 2026-12-28

### 1. Configuration

- Kafka integrated with the FastAPI gateway.
- PostgreSQL transactional outbox enabled.
- Producer acknowledgements: acks=all.
- Producer retries: 5.
- Outbox dispatch lease: 60 seconds.
- Consumer manual offset commits enabled.
- Consumer processing attempts: 3.
- Dead-letter topic: claim.submitted.dlq.

### 2. Automated Test Results

| Test category | Passed |
|---|---:|
| Kafka outbox | 3 |
| Kafka processor | 4 |
| Kafka worker | 3 |
| Gateway lifecycle | 2 |
| Total | 12 |

- Execution time: 28.33 seconds.
- Failed tests: 0.
- Dependency deprecation warnings: 218.
- Python compilation: PASS.

### 3. Validated Failure Scenarios

- Pending event publication: PASS.
- Publication failure and retry scheduling: PASS.
- Expired outbox lease recovery: PASS.
- Successful claim processing: PASS.
- Partial claim failure handling: PASS.
- Complete claim failure handling: PASS.
- Duplicate verdict prevention: PASS.
- Offset commit after successful processing: PASS.
- Processing retries and dead-letter routing: PASS.
- No offset commit when DLQ publication fails: PASS.
- Gateway dispatcher lifecycle: PASS.
- In-flight dispatch protection during shutdown: PASS.

### 4. Live End-to-End Validation

Previously validated workflow:

1. Claim submitted through the gateway.
2. Kafka worker consumed the claim event.
3. LangGraph verification workflow executed.
4. Groq returned a supported verdict.
5. Ten evidence items were persisted.
6. Kafka offset was committed.

Result: PASS.

### 5. Reliability Guarantees

- Transactional outbox reduces lost-event risk.
- Inbox-based idempotency protects persisted results.
- Manual offset commits prevent premature acknowledgement.
- Retry and dead-letter handling isolate processing failures.
- Graceful shutdown protects in-flight dispatch operations.

### 6. Limitations

- Delivery is at-least-once, not exactly-once.
- Duplicate events may still be delivered.
- Concurrent duplicates may execute the graph more than once.
- Dedicated consumers for verdict.issued and feedback.given
  are not implemented.
- Kafka dependency deprecation warnings remain.
- Production monitoring and deployment validation remain pending.

### 7. Overall Result

- Focused automated validation: PASS.
- Previously demonstrated live workflow: PASS.
- Production readiness: Not yet validated.

## 8. Day 11 - RAGAS Evaluation Results

- Evaluator unit tests: 4 passed.
- Evaluation worker tests: 5 passed.
- Outbox tests: 4 passed.
- Full suite before the final labelled-context change: 386 passed.
- Fresh end-to-end evaluation: PASS.
- Judge model: openai/gpt-oss-20b.
- Faithfulness: 1.0.
- Context Precision: 0.99999999998.
- Evaluation score successfully persisted in PostgreSQL.
- Groq returned HTTP 429 during evaluation; automatic retries recovered and the job completed.

The labelled-context change preserves evidence identity using title and source metadata. The fresh validation improved Faithfulness from the earlier observed 0.0 to 1.0.

These are results from one fresh validation run, not a general accuracy guarantee.

The full test suite has not yet been rerun after the final evaluator change.
Production readiness remains unvalidated.

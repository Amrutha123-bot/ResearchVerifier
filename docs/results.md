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

## 9. Day 12 â€” MCP Server: Validation Results

### 9.1 Environment and dependency

- MCP SDK installed: `1.30.0`.
- Dependency constraint in `requirements.txt`: `mcp<2`.
- Transport tested: MCP standard input/output (stdio).
- Database used for protocol integration testing: dedicated PostgreSQL test database.

### 9.2 MCP tool registration

Expected tools: 6.

| Tool | Category | Registration |
|---|---|---|
| `search_docs` | Read | Implemented |
| `web_search` | Read | Implemented |
| `verify_claim` | Read | Implemented |
| `add_document` | Write | Implemented |
| `delete_document` | Write | Implemented |
| `correct_verdict` | Write | Implemented |

All six expected tools were included in the MCP server implementation.

### 9.3 Protocol integration results

Test command:

`pytest .\tests\test_mcp_protocol.py -v -s`

Measured result:

- Pytest tests passed: 1.
- Invalid-input protocol checks passed: 20/20.
- Successful protocol calls: 4/4.
- Total individual protocol checks: 24/24.
- Test execution time: 29.02 seconds.

**Protocol check pass rate:**

\[
\frac{24}{24}\times100=100\%
\]

This is the pass rate for the selected protocol test cases, not a production reliability measurement.

The 20 invalid-input cases were correctly rejected. The four successful calls verified valid tool invocation through the MCP protocol.

The successful write calls verified pending-action request acceptance; they did not independently demonstrate approval and execution.

### 9.4 Human approval and execution results

Test command:

`pytest .\tests\test_mcp_approval.py .\tests\test_mcp_execution.py -v`

Measured result:

| Test suite | Passed |
|---|---:|
| Approval workflow | 5 |
| Approved-action execution | 9 |
| Combined | 14 |

Combined execution time: 3.26 seconds.

The tests cover approval decisions, rejection behavior, execution authorization, operation handlers, execution tracking and idempotency.

### 9.5 Overall Day 12 focused validation

| Measurement | Result |
|---|---:|
| MCP protocol pytest tests | 1 passed |
| Approval pytest tests | 5 passed |
| Execution pytest tests | 9 passed |
| Total pytest tests across these runs | 15 passed |
| Individual protocol checks | 24/24 passed |
| Focused test failures | 0 |

The 24 protocol checks are assertions within the protocol integration test. They must not be added to the 15 pytest tests as though they were separate pytest test cases.

### 9.6 Validation coverage

The implementation has focused test coverage for:

- MCP tool protocol invocation.
- Invalid tool inputs.
- Successful tool requests.
- Human approval and rejection.
- Prevention of unauthorized execution.
- Duplicate decision protection.
- Approved document addition.
- Approved document deletion.
- Verdict correction.
- Execution status and idempotency.

### 9.7 Outstanding validation

The following results have not yet been measured or established:

- Full project test-suite result after Day 12 implementation.
- End-to-end MCP client workflow against a broader set of real application data.
- Security testing of all MCP tool permissions.
- Concurrency and failure-injection testing for filesystem and Qdrant deletion.
- Production deployment and operational reliability.

**Important:** The earlier Day 11 full-suite result of 386 passed tests is not a Day 12 regression result. It must not be reused as evidence that the current complete project suite passes.

### 9.8 Day 12 result

The focused MCP protocol, approval and execution tests passed.

The measured protocol pass rate was 24/24 for the selected checks. Approval and execution validation produced 14 passing pytest tests.

Core implementation and focused validation are complete. Full regression, security review and production-readiness validation remain pending.
## 10. Locust smoke benchmark (2026-12-31)

Configuration: 5 virtual users, 1 user/second ramp-up, 30-second run. The test covered submission creation during user setup and submission retrieval.

| Endpoint | Requests | Failures | Average | p50 | p95 |
|---|---:|---:|---:|---:|---:|
| GET /submissions/{id} | 141 | 0 | 13.04 ms | 13 ms | 18 ms |
| POST /submissions (setup) | 5 | 0 | 55.39 ms | 61 ms | 120 ms |
| Aggregated | 146 | 0 | 14.49 ms | 13 ms | 19 ms |

Failure rate: 0% (146 requests).

Limitations:
- This is a small smoke test, not a high-concurrency benchmark.
- POST latency percentiles are based on only 5 samples.
- The test does not exercise the claim verification workflow.

Artifacts:
- `results/locust_final_stats.csv`
- `results/locust_final_stats_history.csv`
- `results/locust_final_failures.csv`
- `results/locust_final_exceptions.csv`

## 11. Full regression suite (2026-12-31)

Command: `pytest -q`

Database: `verifier_test` via `TEST_POSTGRES_URL`.

| Metric | Result |
|---|---:|
| Passed | 434 |
| Failed | 0 |
| Warnings | 219 |
| Duration | 82.61 seconds |

Result: Full project test suite passed. No test failures.

Warnings are deprecations from `langchain-community` and Kafka/importlib.resources dependencies; they did not affect the test result.

## 12. Live end-to-end claim verification and RAGAS evaluation (2026-12-30)

A live workflow was executed through the application API:

1. Created a submission using `POST /submissions`.
2. Added a claim using `POST /submissions/{id}/claims`.
3. Requested verification using `POST /submissions/{id}/verify`.
4. Retrieved the completed claim and its verdict using `GET /claims/{claim_id}`.
5. Confirmed that the evaluation worker persisted a RAGAS evaluation in PostgreSQL.

### 12.1 Persisted evaluation result

The following database query confirmed an evaluation record for the same verdict returned by the API:

``## 12. Live end-to-end claim verification and RAGAS evaluation (2026-12-30)

A live workflow was executed through the application API:

1. Created a submission using POST /submissions.
2. Added a claim using POST /submissions/{id}/claims.
3. Requested verification using POST /submissions/{id}/verify.
4. Retrieved the completed claim and verdict using GET /claims/{claim_id}.
5. Confirmed that the evaluation worker persisted a RAGAS evaluation in PostgreSQL.

### 12.1 Persisted evaluation result

The database confirmed an evaluation record for the same verdict returned by the API.

| Metric | Result |
|---|---|
| Verdict ID | 884d0bd9-f322-47fb-9088-a37e1d8d2dbf |
| EvalScore ID | 905bba9b-6ad1-48dc-a542-ad2258bf8d07 |
| Faithfulness | 0.3333 |
| Context precision | 0.7679 |
| Judge model | openai/gpt-oss-20b |

### 12.2 Result and limitations

The live claim-to-verdict-to-evaluation pipeline completed successfully, and the RAGAS scores were persisted in PostgreSQL.

The evaluation worker encountered transient Groq rate-limit responses during processing; retries allowed evaluation to complete.

This is one successful live end-to-end sample, not a statistically representative benchmark. The faithfulness score of 0.3333 is a quality concern. Some retrieved document snippets were noisy or weakly relevant, so retrieval relevance and answer grounding need further improvement and validation.

This result establishes that the asynchronous evaluation pipeline works end to end. It does not establish production-level retrieval quality or reliability.




## 2026-12-31 â€” Consolidated validation report
- Created and verified: docs/validation_report.md (12 sections).
- Documents golden-set, regression, Redis, RabbitMQ, Kafka, RAGAS, MCP and Locust measurements, evidence paths, limitations and remaining work.
- Latest recorded full regression: 434 passed, 0 failed (82.61s).
- Latest Locust smoke: 146 requests, 0 failures; five users for 30 seconds.
- Golden set: 40/40 correct; expected-page retrieval 39/40. G031 was correctly classified despite missing its expected page.
- Next: review the report and synchronize remaining delivery tasks; do not repeat successful tests without a code change or evidence gap.


## 2026-12-31 — Document evidence relevance filtering

- Implemented a document-evidence filter in `services/agent_service/nodes.py`.
- Document results with `rerank_score < 0.0` are excluded; missing scores are also excluded.
- Existing web and academic evidence remain unaffected.
- The `0.0` threshold is provisional and requires future calibration.
- Added `tests/test_retrieval_node.py`.
- Updated graph test fixtures to include realistic reranker scores.
- Focused validation: `pytest -q .\tests\test_retrieval_node.py .\tests\test_agent_graph.py` — **10 passed in 21.34s**.

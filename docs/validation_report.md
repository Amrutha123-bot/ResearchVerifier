# Research Verifier — Consolidated Validation Report

**Report date:** 2026-12-31  
**Repository:** ResearchVerifier  
**Evidence policy:** Only measured results are reported. Historical runs are kept separate when their configurations or outcomes differ.

## 1. Executive summary

| Validation area | Measured result | Interpretation |
|---|---|---|
| Golden-set evaluation | 40/40 correct; 100% accuracy | All 40 evaluated claims were classified correctly in this run |
| Golden-set Macro-F1 | 1.0000 | Perfect measured class-level F1 on this dataset |
| Expected-page retrieval | 39/40; 97.5% | Retrieval diagnostic, not answer accuracy |
| Full regression | 434 passed, 0 failed | Latest recorded full-suite run |
| Locust final smoke | 146 requests, 0 failures | Clean low-concurrency smoke run |
| Redis rate limiter | 10 allowed, 40 blocked out of 50 concurrent requests | Expected fixed-window behavior observed |
| Redis cache benchmark | 68.78% median reduction in the documented 100/1000-iteration run | Local cache benchmark with mocked LLM |
| RabbitMQ crash recovery | Redelivery and lease recovery passed | Indexing was stubbed; Qdrant recovery not proven |
| Kafka focused tests | 12 passed, 0 failed | Focused automated integration coverage |
| MCP focused tests | 15 passed, 0 failed; 24/24 protocol assertions | Focused protocol, approval and execution validation |
| RAGAS | Multiple distinct evaluation results | Scores vary by run; do not merge them into one score |

These results demonstrate substantial implementation and test coverage. They do not establish production readiness, high-concurrency capacity, or general model accuracy beyond the evaluated dataset.

## 2. Golden-set answer-quality evaluation

### 2.1 Document-only baseline

**Artifact:** `results/baseline_summary.txt`  
**Dataset:** `data/golden_set.csv`  
**Source document:** `demo2.pdf`  
**Claims:** 30

| Metric | Result |
|---|---:|
| Correct predictions | 30/30 |
| Accuracy | 100.00% |
| Macro-F1 | 1.0000 |
| Mean end-to-end latency | 12,224.29 ms |
| Expected-page retrieval hits | 30/30 |

Class distribution:
- Supported: 25
- Refuted: 4
- Not enough information: 1

All three classes had measured precision, recall and F1 of 1.0000 in this 30-claim evaluation.

### 2.2 Expanded 40-claim golden-set evaluation

**Artifact:** `results/golden_summary.txt`  
**Per-claim evidence:** `results/golden_evaluation.csv`  
**Dataset:** `data/golden_set.csv`  
**Source documents:** `demo1.pdf`, `demo2.pdf`  
**Claims:** 40

| Metric | Result |
|---|---:|
| Correct predictions | 40/40 |
| Failed predictions | 0 |
| Accuracy | 100.00% |
| Macro-F1 | 1.0000 |
| Mean end-to-end latency | 13,666.08 ms |
| Expected-page retrieval hits | 39/40 |

Class distribution:
- Supported: 33
- Refuted: 6
- Not enough information: 1

Per-class precision, recall and F1 were each 1.0000 in this evaluation.

### 2.3 Retrieval miss investigation

The only expected-page miss was **G031**:

- Claim: "The B.Sc. programme consists of eight semesters over four years."
- Expected page: 6
- Retrieved pages: 16, 17, 19, 7, 8
- Evidence count: 5
- Expected label: supported
- Predicted label: supported
- Correct prediction: true

This distinction is essential:
- Answer accuracy was 40/40.
- Expected-page retrieval was 39/40.
- G031 was classified correctly despite the expected page not appearing in the retrieved-page list.

Expected-page retrieval measures whether a particular expected page appeared in retrieval results. It is not a substitute for answer correctness and must not be counted as a classification failure.

**Limitations:** The 40 claims are a finite evaluation set from two source documents. A 100% score on this dataset is not a guarantee of 100% accuracy on unseen documents or arbitrary claims. Mean latency is not a p50 or p95 latency measurement.

## 3. Automated regression testing

**Latest recorded full-suite run:** 2026-12-31

Command:

`$env:TEST_POSTGRES_URL="postgresql://postgres:postgres@127.0.0.1:5432/verifier_test"; pytest -q`

| Metric | Result |
|---|---:|
| Passed | 434 |
| Failed | 0 |
| Warnings | 219 |
| Execution time | 82.61 seconds |

The suite contained 31 test modules covering API behavior, agent graph, chunking, configuration, document leases, embeddings, evaluation, evidence quality, hybrid retrieval, ingestion, Kafka, LLM client, MCP, database models, outbox, PDF parsing, Qdrant, rate limiting, reranking, schemas, verification and web search.

The 434 passing tests are the latest recorded full-regression result. Earlier historical suite counts (355, 386 and others) refer to earlier implementation states and must not be added to the latest count.

Warnings were primarily dependency deprecations, including LangChain community and Kafka/importlib.resources warnings. The test result was successful, but dependency warnings remain technical debt.

**Important:** Do not rerun the full suite merely to reproduce this result. Rerun it only if relevant code changes invalidate the recorded evidence.

## 4. Redis validation

### 4.1 Fixed-window rate limiter

**Recorded date:** 2026-12-21  
**Configuration:** 10 requests per client IP, 60-second window, Redis expiry 60 seconds.

Real Redis integration:
- First 10 requests: allowed.
- 11th request: blocked.
- Redis TTL observed: 60 seconds.
- Result: PASS.

Concurrent request experiment:
- Total requests: 50.
- Worker threads: 20.
- Allowed: 10.
- Blocked: 40.
- Final Redis counter: 50.
- Result: PASS.

The implementation uses a Redis Lua fixed-window limiter. Middleware is applied to the relevant claims and submissions endpoints.

### 4.2 Verdict-cache benchmark

**Documented run:** 2026-12-22  
**Artifact/documentation:** `docs/results.md`  
**Configuration:** 100 cold-cache iterations, 1,000 warm-cache iterations, mocked LLM, 24-hour default cache expiry.

| Metric | Cold cache | Warm cache |
|---|---:|---:|
| Mean latency | 19.916 ms | 7.915 ms |
| Median latency | 13.758 ms | 4.296 ms |
| P95 latency | 39.251 ms | 25.418 ms |
| Minimum | 6.515 ms | 2.625 ms |
| Maximum | 117.524 ms | 35.781 ms |

- Median latency reduction: 68.78%.
- Approximate median speed improvement: 3.2x.
- Mock LLM calls: 100 cold; 1 total including warm-cache priming.
- Result: PASS.

A separate later 500-request benchmark was also recorded during project work:
- Cold median: 20.893 ms; P95: 38.600 ms.
- Warm median: 9.750 ms; P95: 26.662 ms.
- Approximate median reduction: 53.3%.

These are separate benchmark runs with different iteration counts and measured values. They must not be combined or presented as one experiment.

**Limitations:** The documented benchmark used a mocked LLM and measures local cache behavior, not end-to-end production LLM latency. Hardware, load and network conditions affect these measurements.

## 5. RabbitMQ ingestion and crash recovery

### 5.1 Worker and queue behavior

The ingestion pipeline uses:
- Manual message acknowledgements.
- Worker prefetch set to 1.
- Retry delays of 10, 30 and 60 seconds.
- A dead-letter exchange and dead-letter queue.
- Publisher confirms.
- A document lease with a 300-second duration.
- A dedicated lease-recovery queue with a 310-second delay.

Lease state records ownership, start time, expiry and attempts. The worker avoids duplicate processing while a valid lease is active.

### 5.2 Automated tests and crash experiment

Recorded focused results:
- Ingestion-worker tests: 10 passed.
- Document-lease tests: 6 passed.
- Python compilation: PASS.
- RabbitMQ redelivery experiment: PASS.

Crash-recovery experiment:
1. Worker acquired a document lease.
2. Worker process was forcibly terminated.
3. RabbitMQ redelivered the unacknowledged message.
4. Active lease prevented duplicate processing.
5. Test lease expiry was simulated.
6. Recovery processing completed.
7. Final document status: indexed.
8. Processing attempts: 2.

A second recovery run on 2026-12-27 also passed with two processing attempts.

**Limitations:** The chaos harness used an empty PDF fixture and stubbed indexing. Lease expiry was simulated rather than waiting for the full lease duration. This validates redelivery and lease protection, not real Qdrant indexing recovery or the complete production retry path.

## 6. Kafka and transactional event processing

**Recorded date:** 2026-12-28

Configuration:
- Producer acknowledgements: `acks=all`.
- Producer retries: 5.
- Transactional outbox dispatch lease: 60 seconds.
- Consumer manual offset commits.
- Maximum processing attempts: 3.
- Dead-letter topic: `claim.submitted.dlq`.

Focused automated results:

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

Validated scenarios:
- Pending event publication.
- Publication failure and retry scheduling.
- Expired outbox lease recovery.
- Successful claim processing.
- Partial and complete claim failure handling.
- Duplicate verdict prevention.
- Offset commit after successful processing.
- Retry and dead-letter routing.
- No offset commit when DLQ publication fails.
- Gateway dispatcher lifecycle.
- In-flight dispatch protection during shutdown.

A previously demonstrated live workflow submitted a claim through the gateway, processed it with a Kafka worker and LangGraph, generated a supported verdict, persisted ten evidence items and committed the Kafka offset.

**Reliability qualification:** The design provides at-least-once delivery, not exactly-once execution. Duplicate events can still be delivered, and concurrent duplicates may execute graph work more than once. Dedicated consumers for all emitted event types and production monitoring remain outstanding.

## 7. RAGAS evaluation

RAGAS results must be read as individual runs, not averaged together.

### 7.1 Earlier Day 11 evaluation

Recorded results:
- Evaluator unit tests: 4 passed.
- Evaluation-worker tests: 5 passed.
- Outbox tests: 4 passed.
- Earlier full suite before the final labelled-context change: 386 passed.
- Fresh evaluation: PASS.
- Judge model: `openai/gpt-oss-20b`.
- Faithfulness: 1.0000.
- Context precision: approximately 1.0000 (0.99999999998).
- Evaluation score persisted in PostgreSQL.

The labelled-context change preserved evidence identity using title and source metadata. The evaluation improved faithfulness from an earlier observed 0.0 to 1.0 in that validation run.

### 7.2 Later live end-to-end evaluation sample

A later live claim-verification workflow produced:
- Faithfulness: 0.3333333333.
- Context precision: 0.7678571428.
- Judge model: `openai/gpt-oss-20b`.
- EvalScore persisted in PostgreSQL.
- Groq returned HTTP 429 during evaluation; retries recovered and the job completed.

The workflow returned eight evidence records: five document records and three academic records. The sample included some noisy document snippets. The lower faithfulness score is a meaningful retrieval/grounding quality warning.

### 7.3 Interpretation

The earlier near-perfect RAGAS result and later lower score are not contradictory records to erase. They are separate evaluation samples with different retrieved contexts and outcomes.

Neither sample alone establishes general faithfulness or context precision across the system. More diverse claims and repeated evaluations are needed.

## 8. MCP server validation

Environment:
- MCP SDK: 1.30.0.
- Dependency constraint: `mcp<2`.
- Transport: standard input/output (stdio).
- Dedicated PostgreSQL test database.

Six expected tools were implemented:
- Read: `search_docs`, `web_search`, `verify_claim`.
- Write: `add_document`, `delete_document`, `correct_verdict`.

Protocol test:
- Pytest tests passed: 1.
- Invalid-input protocol checks: 20/20.
- Successful protocol calls: 4/4.
- Total individual protocol assertions: 24/24.
- Execution time: 29.02 seconds.

Approval and execution:
- Approval workflow: 5 passed.
- Approved-action execution: 9 passed.
- Combined: 14 passed.
- Execution time: 3.26 seconds.

Total focused MCP pytest tests: 15 passed, 0 failed. The 24 protocol assertions are checks inside the protocol test and must not be added to the pytest test count.

Coverage includes invalid inputs, valid tool invocation, approval and rejection, execution authorization, duplicate decision protection, document addition/deletion, verdict correction, execution tracking and idempotency.

**Limitations:** Broad security testing of all permissions, concurrency/failure injection for filesystem and Qdrant deletion, and a wider real-data MCP client workflow remain unverified.

## 9. Locust load-test history

The three recorded runs are shown separately because their outcomes differ.

### 9.1 Initial smoke run

**Artifact prefix:** `results/locust_smoke_`  
**Run date:** 2026-12-30

| Metric | Result |
|---|---:|
| Requests | 149 |
| Failures | 139 |
| Failure rate | 93.29% |

Failure detail:
- POST `/submissions`: 139 HTTP 429 responses.
- The failure CSV recorded no additional exception rows.

### 9.2 Read-smoke run

**Artifact prefix:** `results/locust_read_smoke_`  
**Run date:** 2026-12-30

| Metric | Result |
|---|---:|
| Requests | 92 |
| Failures | 82 |
| Failure rate | 89.13% |

Failure detail:
- GET `/submissions/{id}`: 79 HTTP 429 responses.
- POST `/submissions` setup: 3 HTTP 429 responses.
- The three setup failures prevented some Locust users from creating their test submission.

### 9.3 Final smoke run

**Artifact prefix:** `results/locust_final_`  
**Configuration:** 5 users, ramp-up 1 user/second, 30 seconds.

| Request | Count | Failures | Median | Average |
|---|---:|---:|---:|---:|
| GET `/submissions/{id}` | 141 | 0 | 13 ms | 13.04 ms |
| POST `/submissions` setup | 5 | 0 | 61 ms | 55.39 ms |
| Aggregate | 146 | 0 | 13 ms | 14.49 ms |

- Aggregate P95: 19 ms.
- Total requests: 146.
- Total failures: 0.
- Exceptions: 0.

Final artifacts:
- `results/locust_final_stats.csv`
- `results/locust_final_stats_history.csv`
- `results/locust_final_failures.csv`
- `results/locust_final_exceptions.csv`

### 9.4 Interpretation and limitations

The first two runs encountered HTTP 429 responses from the configured rate limiter. This is consistent with the request pattern exceeding the configured request allowance; it is not evidence of a server crash.

The final run demonstrates a clean five-user, 30-second smoke test for submission creation and retrieval. It does not validate the claim-verification endpoint, high concurrency, sustained throughput, or production capacity. Only five setup POST samples were collected, so their percentiles are not statistically robust.

## 10. Evidence inventory

### Evaluation
- `data/golden_set.csv`
- `results/baseline_summary.txt`
- `results/baseline_document_only.csv`
- `results/golden_summary.txt`
- `results/golden_evaluation.csv`

### Load testing
- `loadtest/locustfile.py`
- `results/locust_smoke_stats.csv`
- `results/locust_smoke_stats_history.csv`
- `results/locust_smoke_failures.csv`
- `results/locust_smoke_exceptions.csv`
- `results/locust_read_smoke_stats.csv`
- `results/locust_read_smoke_stats_history.csv`
- `results/locust_read_smoke_failures.csv`
- `results/locust_read_smoke_exceptions.csv`
- `results/locust_final_stats.csv`
- `results/locust_final_stats_history.csv`
- `results/locust_final_failures.csv`
- `results/locust_final_exceptions.csv`

### Test code
The `tests/` directory contains 31 test modules. The latest recorded full regression result is 434 passed, 0 failed.

## 11. Outstanding validation and delivery work

The following must not be represented as complete based on the evidence above:

1. Retrieval ablation comparison: dense vs hybrid vs reranking vs Tavily fallback, with comparable accuracy and RAGAS measurements.
2. Broader RAGAS evaluation across a larger and more varied claim set.
3. Locust testing at higher user counts and against the actual verification workflow, with p50/p95 and failure-rate reporting.
4. Real Qdrant indexing recovery during worker crash and complete retry/dead-letter recovery.
5. MCP security, concurrency and filesystem/Qdrant failure-injection tests.
6. Feedback from approximately 10 real users.
7. Public deployment, operational monitoring and production-readiness checks.
8. Live demo/video, GitHub publication and one-page engineering write-up.
9. Final review of modified/untracked files and safe Git commit preparation.

## 12. Overall assessment

**Measured and demonstrated:** A 40-claim golden-set evaluation with 100% classification accuracy and Macro-F1 1.0; a 434-test passing regression run; focused Redis, RabbitMQ, Kafka and MCP validation; multiple RAGAS evaluation samples; and a clean 146-request low-concurrency Locust smoke run.

**Not yet established:** Generalization beyond the golden dataset, complete retrieval quality, high-load capacity, real Qdrant crash recovery, comprehensive security, production operations or public deployment.

The project has meaningful measured engineering evidence. The next work should improve and document the remaining gaps rather than repeat already successful tests.

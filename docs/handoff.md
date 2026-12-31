# Handoff: Research Verifier (read this first)

Paste this whole file into any AI tool as the first message, or save it in the repo as `docs/handoff.md`. It replaces the earlier chat, which the new tool cannot see.

## Who and why

- Student at SRM University AP (B.Tech CSE) aiming for AI/ML Engineer internships. Product-based and service-based companies are both targets.
- Goal: a project that is measurably stronger than competitive resumes, whose evidence is real numbers (latency, accuracy, RAGAS scores), a live demo, a GitHub repo and some real users.
- Constraints: free tiers only. Laptop with a 4 GB GPU (Google Colab allowed for batch work). RAM and OS still unknown.
- Timeline: 15 days, Day 1 = 9 Dec 2026, Day 15 = 23 Dec 2026. DSA runs in parallel, 2 problems a day.
- Counselor's required stack: RAGAS, Tavily, FastAPI, Hugging Face, Docker (containerize everything), Kafka, RabbitMQ, Redis. Also learn distributed systems and microservices.
- Also wanted from the video list: Ollama, self-hosted n8n on Docker, n8n AI agents, LangGraph, a vector DB, tool/function calling, multimodal input, MCP, prompt writing, and understanding the whole deploy pipeline.

## Decision log

1. Started from a RAG chatbot over a handbook. Rejected as too common.
2. Considered a claim-verification engine, an LLM eval platform, a research analyst and a competitor-research pipeline.
3. Rejected the video's competitor-research project as the main one: it is no-code, relies on residential proxies to avoid blocking (terms-of-service risk), and shows little engineering. Proxies and scraping stay out.
4. Rejected the voice receptionist: the stack does not fit, and stronger competitor resumes already show voice work.
5. Chosen: **Research Verifier**, a multimodal claim-checking assistant. Every counselor-required tool has a real job in it.
6. Adding a tool only after its absence hurts. Each step must produce a measurement.

## Project

Users submit a claim as text, a PDF or a screenshot. A LangGraph agent decides whether to search the user's documents (Qdrant), the web (Tavily), or both. It returns a verdict (supported, refuted, not enough info) with cited evidence. Every verdict is scored in the background by RAGAS.

MVP only: text and image claims, document upload, cited verdict, background scores, 3 screens (submit, result, history).
Out of scope for now: voice, multi-user accounts, Kubernetes, fine-tuning.

## Services (4)

1. `gateway` (FastAPI): API, Redis rate limiting, job status.
2. `ingest-worker`: RabbitMQ consumer that chunks, embeds (Hugging Face bge-small) and stores in Qdrant.
3. `agent-service`: LangGraph agent with tools `search_docs`, `web_search`, `verify_claim`.
4. `eval-worker`: RabbitMQ consumer that runs RAGAS and stores scores.

## Tool jobs

| Tool | Job |
|---|---|
| Ollama | Local LLM (about 3B text) and a small vision model for screenshots |
| LangGraph | Agent graph: route, retrieve, verify, answer |
| Qdrant | Vector DB for documents |
| Hugging Face | Embeddings and reranker, run on CPU |
| Tavily | Web evidence when documents do not cover a claim |
| FastAPI | Gateway and service APIs |
| Redis | Verdict and Tavily cache, rate limits, job status |
| RabbitMQ | Commands: ingest and eval jobs, retries, dead-letter queue |
| Kafka | Events: `claim.submitted`, `verdict.issued`, `feedback.given`; replayable |
| RAGAS | Faithfulness and context precision scoring (judge: Colab or free API) |
| MCP server | Exposes tools to Claude Code; write tools need human approval |
| n8n | Intake (Telegram or email) and a weekly summary via an AI Agent node |
| Docker Compose, GitHub Actions | Reproducible startup, CI, deployment |

Kafka versus RabbitMQ, in one line: RabbitMQ carries "do this job" (one consumer, ack and retry). Kafka carries "this happened" (an event log many consumers can replay). At this scale the split is partly a learning choice, and the README should say so.

## Data model (database-independent)

Document, Chunk, Claim (text or image), Verdict (label, explanation, confidence), Evidence (doc or web, snippet), EvalScore (faithfulness, context precision), Feedback (rating).

## API

`POST /documents`, `POST /claims` (returns a job id), `GET /claims/{id}`, `POST /verdicts/{id}/feedback`, `GET /metrics`.

## Failure cases to design for

- Worker dies mid-job: redelivery with idempotent handling keyed by id.
- Tavily rate-limited: fall back to documents and mark the verdict "limited evidence".
- Model too slow: timeout and mark the claim failed.
- Eval lags behind: the answer returns first and scores arrive later.

## MCP server (video project #4)

Python MCP SDK. Read tools: `search_docs`, `web_search`, `verify_claim`. Write tools: `add_document`, `delete_document`, `correct_verdict`, each returning a pending action that a human must approve, with every approval or rejection logged. Write about 20 test calls (reads, approved writes, rejected writes, bad inputs) and record the measured pass rate.

## 15-day plan

| Days | Phase | Work |
|---|---|---|
| 1 | Design | Repo, design doc, diagram, wireframes, 10 golden claims, install Docker and Ollama |
| 2-3 | Foundations | Compose with Ollama and n8n, prompts, FastAPI gateway, model comparison |
| 4-6 | Agent core | Qdrant, ingestion, LangGraph, Tavily, hybrid retrieval and reranker, baseline accuracy |
| 7-9 | Distributed | Redis cache, RabbitMQ workers, chaos test (kill a worker, lose nothing) |
| 10-11 | Events and eval | Kafka events, RAGAS eval-worker, `/metrics` |
| 12-13 | MCP and vision | MCP server with approvals, screenshot input, n8n agent, ablation table, 10 real users |
| 14-15 | Ship | Locust load test, GitHub Actions, demo, README, write-up, demo video, resume |

Daily: 2 DSA problems and 5 lines in `LEARNINGS.md` (what it is, why it is here, what broke, what to say in an interview).

If behind, cut in this order: Kafka, then vision input, then deployment. Never cut RAGAS, the RabbitMQ worker, the chaos test or the MCP server.

## Evidence that must exist by Day 15 (measured only)

- Golden set of 40 hand-verified claims with sources.
- Ablation table: dense, hybrid, plus rerank, plus Tavily fallback, scored with RAGAS and accuracy.
- p50 and p95 latency with and without the cache; p95 at N concurrent users (Locust).
- Chaos-test write-up.
- MCP pass rate.
- Feedback from about 10 real users.
- Live demo or demo video, GitHub repo, 1-page engineering write-up.

## Resume notes

- Current resume has no metrics, a CRUD-style lead project (ChefKart), generic AI skills wording, and Education placed first.
- Fixes: add measured numbers, lead with the two strongest AI projects, name specifics (hybrid retrieval, reranking, RAGAS, queues), reorder to Education, Experience, Projects, Skills, Achievements, and add live demo links.
- Never invent a metric.

## Rules for any AI helping here

- Plan before writing code. One service at a time, with tests.
- Do not give code the student cannot explain. Teach each piece when asked.
- Only report numbers that were actually measured.
- Verify free-tier limits on each provider's current pricing page before depending on them.
- Keep proxies and terms-of-service-violating scraping out of the project.

## Still open

1. Laptop RAM (Kafka plus RabbitMQ, Redis, Qdrant and services want about 8 GB free).
2. Operating system (Windows with WSL2 or Linux).
3. Which hosted free LLM to use as a fallback (Groq, Gemini or OpenRouter).
4. Document domain for the demo (SRM AP handbook was the default).
5. Where to host the public demo within free limits.

---

## Session Handoff - 2026-12-28

### Current milestone

Day 10 - Kafka integration

Implementation and focused validation completed.
Next milestone: Day 11 - RAGAS evaluation and metrics.

### 1. Current environment

- Windows 11, PowerShell, WSL2 and Docker Desktop.
- Python 3.11 virtual environment: .venv.
- PostgreSQL, Redis, RabbitMQ, Qdrant and Kafka integrated.
- Groq model: openai/gpt-oss-20b.
- Embedding model: BGE-small-en-v1.5, 384 dimensions.
- Use python -m pytest rather than pytest directly.
- Host-side test database must use 127.0.0.1.

### 2. Completed Day 10 implementation

- Kafka domain event publishing.
- PostgreSQL transactional Kafka outbox.
- Outbox publication retries and lease recovery.
- Claim submission consumer.
- Inbox-based duplicate protection.
- Manual Kafka offset commits.
- Processing retries and dead-letter routing.
- Graceful shutdown with in-flight dispatch protection.

### 3. Architecture decisions

RabbitMQ handles background commands such as document
ingestion and evaluation jobs.

Kafka carries replayable domain events:

- claim.submitted
- verdict.issued
- feedback.given

Only claim.submitted currently has a dedicated consumer.

The system uses at-least-once delivery with idempotent
persistence. It does not guarantee exactly-once processing.

### 4. Validation evidence

- Kafka outbox tests: 3 passed.
- Kafka processor tests: 4 passed.
- Kafka worker tests: 3 passed.
- Gateway lifecycle tests: 2 passed.
- Total focused tests: 12 passed.
- Execution time: 28.33 seconds.
- Dependency deprecation warnings: 218.
- Python compilation: PASS.

Previously validated live workflow:

1. Submit a claim through the gateway.
2. Consume the Kafka event.
3. Execute LangGraph verification.
4. Generate a supported verdict.
5. Persist 10 evidence items.
6. Commit the Kafka offset.

### 5. Known limitations

- Duplicate event delivery remains possible.
- Concurrent duplicates may execute the graph more than once.
- Dedicated consumers for verdict.issued and feedback.given
  remain unimplemented.
- Kafka dependency deprecation warnings remain.
- Production monitoring and deployment audit are pending.

### 6. Learning status

Detailed Kafka notes are recorded in LEARNINGS.md.

Independent understanding still needs validation:

- Kafka partitions and offsets.
- Consumer groups and replay.
- Transactional outbox failure window.
- At-least-once delivery and idempotency.

### 7. Documentation status

- LEARNINGS.md: detailed Day 10 notes added.
- docs/progress.md: detailed Day 10 progress added.
- docs/results.md: Day 10 validation results added.
- docs/handoff.md: current session handoff.

### 8. Remaining project work

Day 11: Completed. See the Day 11 completion update below and docs/progress.md.

Later milestones:
- MCP approval workflow validation.
- Retrieval ablation and optimization.
- Screenshot and n8n workflow validation.
- Load testing and CI/CD.
- Deployment, monitoring and security audit.
- Final demo, README and portfolio evidence.

### 9. Next exact action

Review Git status and confirm Day 11 implementation and documentation changes before staging. Do not include docker-compose.yml.bak.

Do not repeat completed Kafka tests unnecessarily.

Continue one task at a time, separating implementation,
learning and validation.

### Day 11 completion update

Completed:
- RAGAS evaluator and asynchronous evaluation worker.
- Evaluation retry and dead-letter handling.
- Transactional outbox trigger from verdict processing.
- Prometheus gateway HTTP metrics.
- Evidence-labelled context formatting for RAGAS.
- Focused evaluator tests and fresh live end-to-end validation.

Latest measured live evaluation:
- Faithfulness: 1.0.
- Context Precision: 0.99999999998.
- Judge: openai/gpt-oss-20b.
- Score persisted successfully.

Learning was intentionally skipped at the user's request.

Remaining:
- Rerun the full test suite after the final evaluator change.
- Commit the Day 11 implementation and documentation.
- Continue with Day 12 MCP implementation.

## Current handoff override — 2026-12-31 (02:00 IST)

This section supersedes the older Day 11 next-action notes above.

### Current project state
- Day 11 RAGAS implementation and Day 12 MCP implementation are present.
- Latest full regression: 434 passed, 0 failed (82.61 seconds).
- Locust smoke: 146 requests, 0 failures; aggregate p95 19 ms.
- Live claim-to-verdict-to-RAGAS persistence has been demonstrated.
- Latest recorded live sample: verdict `884d0bd9-f322-47fb-9088-a37e1d8d2dbf`; EvalScore `905bba9b-6ad1-48dc-a542-ad2258bf8d07`; faithfulness 0.3333; context precision 0.7679.
- Detailed evidence is in Section 12 of `docs/results.md`.

### Immediate next action
Perform one fresh live E2E run:
1. Create a submission.
2. Add a claim using `POST /submissions/{submission_id}/claims` with `{"texts":["..."]}`.
3. Verify it using `POST /submissions/{submission_id}/verify` with `{"claim_ids":["..."]}`.
4. Retrieve the completed result using `GET /claims/{claim_id}`.
5. Confirm the matching `eval_scores` row in PostgreSQL.

Record actual IDs, scores and any failures in `docs/results.md`. Do not claim completion until the new run is confirmed.

### Remaining project work
- Investigate retrieval relevance and faithfulness.
- Complete outstanding original handoff evidence: 40 hand-verified claims, retrieval ablation, cache comparison, broader Locust load, chaos write-up, feedback from about 10 users, live demo, GitHub and one-page engineering write-up.
- Review current Git changes before staging or committing.
- Deployment and production readiness remain pending.

Learning tasks remain paused unless explicitly requested. Continue one command at a time and avoid repeating successful tests without a reason.


## 2026-12-31 — Consolidated validation report
- Created and verified: docs/validation_report.md (12 sections).
- Documents golden-set, regression, Redis, RabbitMQ, Kafka, RAGAS, MCP and Locust measurements, evidence paths, limitations and remaining work.
- Latest recorded full regression: 434 passed, 0 failed (82.61s).
- Latest Locust smoke: 146 requests, 0 failures; five users for 30 seconds.
- Golden set: 40/40 correct; expected-page retrieval 39/40. G031 was correctly classified despite missing its expected page.
- Next: review the report and synchronize remaining delivery tasks; do not repeat successful tests without a code change or evidence gap.


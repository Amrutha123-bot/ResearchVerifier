# LEARNINGS

Five lines per tool or topic, written in your own words:
1. What it is
2. Why it is in this project
3. What broke
4. How you fixed it
5. What you would say in an interview

## Day 1

### Docker Desktop & WSL2
- **What**: Container runtime on Windows using WSL2 backend for Linux containers.
- **Why**: All services (Postgres, Redis, RabbitMQ, Qdrant, n8n, Kafka) run in containers for reproducibility.
- **Broke**: Initial WSL2 integration needed Windows feature enable and restart; Docker Desktop memory default too low.
- **Fixed**: Enabled WSL2 in Windows Features, restarted, increased Docker memory to 7.38 GiB in settings.
- **Interview**: "I provisioned a full microservices stack locally using Docker Compose on WSL2, tuning memory to fit 16 GB host RAM."

### Groq API (LLM Provider)
- **What**: Hosted LLM inference API with free tier; model openai/gpt-oss-20b selected.
- **Why**: Primary LLM for claim extraction, evidence classification, verdict generation; avoids local GPU constraints.
- **Broke**: None — API key configured in .env, connectivity test passed first try.
- **Fixed**: N/A — worked out of the box with Python client.
- **Interview**: "Chose Groq over local Ollama because 4 GB VRAM can't reliably run useful models; Groq's free tier gives 20B params at low latency."

### Tavily API (Web Search)
- **What**: Web search API optimized for RAG; returns snippets with URLs and relevance scores.
- **Why**: Evidence source for claims not covered by uploaded documents; fallback when doc retrieval insufficient.
- **Broke**: None — basic search test returned relevant results for SRM campus query.
- **Fixed**: N/A — API key in .env, test script scripts/test_tavily.py passed.
- **Interview**: "Tavily provides structured web evidence with citations; we cache results in Redis (6h TTL) to respect rate limits."

### OpenAlex API (Academic Search)
- **What**: Free open bibliographic database API (250M+ works); no key required but polite to provide email.
- **Why**: Academic evidence source for research claims; returns abstracts, citations, DOIs, publication metadata.
- **Broke**: None — test query for "Retrieval Augmented Generation" returned papers with metadata.
- **Fixed**: N/A — scripts/test_openalex.py works; caching in Redis (24h TTL) for repeated queries.
- **Interview**: "OpenAlex gives us metadata-only academic records; we treat them as discovery signals, not verdict evidence per design rules."

### Golden Dataset (10 Claims)
- **What**: Hand-verified test set with id, claim, label (supported/refuted/not_enough_info), source ref, in_docs flag.
- **Why**: Ground truth for measuring extraction accuracy, verdict accuracy, RAGAS scores; prevents metric fabrication.
- **Broke**: Source validation against actual PDF pages pending — pdfplumber not installed in venv.
- **Fixed**: Deferred to Day 4 when PDF ingestion library is added; labels not changed without verification.
- **Interview**: "Built a 10-claim golden set from SRM handbooks; 4 supported, 3 refuted, 3 not_enough_info — expanding to 40 by Day 15."

### Docker Compose Infrastructure
- **What**: Multi-service orchestration file defining Postgres, Redis, RabbitMQ, Qdrant, n8n with healthchecks and volumes.
- **Why**: One-command reproducible stack; profiles planned for selective service startup (core, events, eval, mcp, automation).
- **Broke**: Kafka not yet added (Day 10); profiles defined in design.md but not implemented in compose.
- **Fixed**: n8n service running on port 5678 with persistent volume; core services healthcheck-passing.
- **Interview**: "Compose file defines 5 core services + n8n with healthchecks; Kafka deferred to Day 10 to manage 7.38 GiB Docker memory."

### Repository Structure & Agent Instructions
- **What**: Standardized layout with services/, common/, scripts/, docs/, data/; CLAUDE.md/AGENTS.md/GEMINI.md for agent context.
- **Why**: Enables tool relay (Claude Code → Gemini CLI → Cursor) with consistent context; docs/design.md is single source of truth.
- **Broke**: Initial CLAUDE.md had outdated info (n8n optional, 8 GB RAM, Ollama primary) — conflicted with Master Playbook v3.0.
- **Fixed**: Updated all three agent files to be concise, reference authoritative docs, reflect 16 GB RAM, Groq primary, n8n/Kafka mandatory.
- **Interview**: "Maintain three sync'd agent instruction files pointing to design.md/decisions.md/playbook.md as authorities — prevents drift across tools."

---

## Pending Learning (Carried to Day 2+)

- [ ] n8n workflow construction and Groq HTTP Request node integration
- [ ] FastAPI dependency injection and Pydantic validation patterns
- [ ] SQLAlchemy async models with PostgreSQL
- [ ] RabbitMQ durable queues, manual ack, dead-letter exchange
- [ ] pdfplumber / PyMuPDF for PDF text extraction and page mapping
- [ ] sentence-transformers embedding pipeline on CPU
- [ ] Qdrant vector upsert with payload filtering
- [ ] LangGraph state graph with conditional edges
- [ ] RAGAS faithfulness and context precision metrics
- [ ] MCP Python SDK FastMCP server with approval workflow


## Day 6 — Agent Core and Hybrid Retrieval

- LangGraph: Controls the retrieval, verification and web-search workflow using conditional routing.
- Hybrid retrieval: Combines dense semantic search and BM25 keyword search using Reciprocal Rank Fusion (RRF).
- Cross-encoder reranking: Reorders retrieved evidence by relevance before verification.
- Tavily fallback: Searches the web when document evidence is insufficient and preserves document evidence if the search fails.
- Bug fixed: Used web_search_attempted instead of web_search_used to prevent repeated searches when Tavily returns no results.
- Validation: All 280 tests passed in 24.02 seconds.
- Baseline: 30/30 golden-set claims classified correctly. This is a small, single-document dataset, not general accuracy.
- Interview takeaway: The agent combines hybrid retrieval, reranking and conditional web fallback to produce evidence-based verdicts.


## Day 10 — Kafka Integration, Event-Driven Architecture and Reliable Event Processing

### 1. What is Kafka?

- **Apache Kafka** is a distributed event-streaming platform used to publish, store and consume events.
- Producers publish events to Kafka topics.
- Consumers subscribe to topics and process events independently.
- Kafka stores events in partitions and maintains offsets so consumers can track their progress.
- Unlike a traditional job queue, Kafka retains an event log that consumers can replay according to their offset and retention configuration.

**Why we use Kafka in Research Verifier:**

Our application has multiple components that need to know when important business events happen. For example, when a user submits a claim, other services may need to verify it, record analytics or trigger notifications.

Kafka allows these services to react independently without tightly coupling them to the original API request.

### 2. Kafka vs RabbitMQ

We use both technologies, but they have different responsibilities.

| RabbitMQ | Kafka |
|---|---|
| Handles background jobs and commands | Handles business events |
| Example: ingest this PDF | Example: a claim was submitted |
| Consumers acknowledge jobs | Consumers track offsets |
| Used for task distribution and retries | Used for event streaming and replay |
| Our PDF ingestion and evaluation workflows | Our domain-event pipeline |

**Important distinction:**

- A command tells a system to perform an action.
- An event records that something has happened.

We use RabbitMQ for commands such as document ingestion and Kafka for events such as `claim.submitted`, `verdict.issued` and `feedback.given`.

### 3. Event architecture implemented

We introduced three domain events:

- `claim.submitted`: A user submitted a claim for verification.
- `verdict.issued`: A verdict was generated.
- `feedback.given`: A user submitted feedback on a verdict.

The current Kafka worker consumes `claim.submitted`. The other events are published for independent downstream consumers.

**High-level flow:**

1. User submits a claim through the FastAPI gateway.
2. The gateway saves the claim and its Kafka outbox event in PostgreSQL.
3. The Kafka outbox dispatcher finds pending events.
4. The dispatcher publishes the event to Kafka.
5. Kafka acknowledges the published message.
6. The dispatcher marks the database outbox event as published.
7. The Kafka worker consumes `claim.submitted`.
8. The worker invokes the claim-processing pipeline.
9. The LangGraph workflow verifies the claim.
10. The processor saves the verdict and related records.
11. A `verdict.issued` event is added to the Kafka outbox.
12. The worker commits the consumed Kafka offset after successful processing.

### 4. Transactional Outbox Pattern

**Problem:**

Suppose an API performs two independent operations:

1. Save a claim in PostgreSQL.
2. Publish a Kafka event.

If the database transaction succeeds but Kafka publishing fails, the claim exists but the worker never receives the event.

If Kafka publishing succeeds but the database transaction rolls back, Kafka may contain an event for data that does not exist.

This is called the dual-write problem.

**Our solution: Transactional Outbox Pattern**

Instead of directly publishing the event inside the request transaction:

1. Save the business record.
2. Save the corresponding event in the outbox table.
3. Commit both changes in the same database transaction.
4. Let a background dispatcher publish pending events to Kafka.
5. Mark successfully published events in PostgreSQL.

This ensures that the business record and its corresponding outbox event are committed atomically.

**Outbox reliability features:**

- Pending and published event statuses.
- Attempt counters.
- Dispatcher ownership and lease expiration.
- Row locking using `FOR UPDATE SKIP LOCKED`.
- A 60-second dispatch lease.
- Retry scheduling after publication failures.
- Error information stored in `last_error`.

The use of `SKIP LOCKED` allows multiple dispatchers to claim different pending events without unnecessarily waiting for one another.

### 5. Kafka Producer Reliability

We configured the Kafka producer with:

- `acks="all"`: Wait for acknowledgement from the required in-sync replicas.
- `retries=5`: Retry eligible publication failures.
- `max_in_flight_requests_per_connection=1`: Preserve ordering while avoiding multiple in-flight requests on a connection.
- `request_timeout_ms=30000`: Configure the request timeout.
- `max_block_ms=15000`: Limit how long producer operations block for metadata or buffer availability.
- `future.get(timeout=30)`: Wait for the broker's publication acknowledgement before treating the send as successful.

The producer is shared by the application and protected by a thread lock during initialization and shutdown.

### 6. At-Least-Once Delivery and Idempotency

An important limitation of the transactional outbox is that it cannot guarantee exactly-once processing across PostgreSQL and Kafka by itself.

Consider this scenario:

1. Dispatcher publishes an event.
2. Kafka acknowledges the event.
3. Dispatcher crashes before updating the outbox row to `published`.
4. The lease expires.
5. Another dispatcher publishes the same event again.

This produces duplicate delivery.

Our architecture therefore uses **at-least-once delivery with idempotent processing**.

The Kafka processor uses an inbox table (`KafkaProcessedEvent`) to record processed event IDs.

It also checks whether the claim has already been processed and protects verdict persistence with database transaction and locking safeguards.

This prevents duplicate event deliveries from creating duplicate persisted verdicts.

### 7. Kafka Worker: Retries, DLQ and Offset Management

The Kafka worker processes `claim.submitted` events.

Important behavior:

- Uses manual offset commits.
- Processes a message before committing its offset.
- Retries failed processing up to three times.
- Uses exponential backoff: 2 seconds and 4 seconds between retries.
- Publishes permanently failed messages to `claim.submitted.dlq`.
- Waits for DLQ broker acknowledgement before committing the original offset.
- Marks the associated claim as failed when processing cannot succeed.
- Handles SIGINT and SIGTERM for graceful worker shutdown.
- Closes Kafka consumer and producer resources.

**Why commit offsets only after processing?**

If a worker commits an offset before successfully processing the event and then crashes, Kafka may not deliver that event again.

By committing after processing, failed or interrupted work can be delivered again.

This is another reason why idempotency is essential.

### 8. Graceful Gateway Shutdown

During testing, we identified a potential shutdown race.

The Kafka dispatcher uses a threadpool to perform synchronous database and Kafka publication work.

Cancelling the asynchronous dispatcher does not automatically stop an operation already running in a worker thread.

If the gateway closed the Kafka producer before that operation completed, the in-flight dispatch could encounter a resource-lifecycle problem.

**Fix implemented:**

- Created a separate task for the in-flight dispatch.
- Used `asyncio.shield()` so cancellation of the dispatcher does not cancel the underlying dispatch task.
- During shutdown, waited for the in-flight dispatch to finish.
- Re-raised cancellation after the dispatch completed.
- Closed the Kafka producer after the dispatcher stopped.

Added a regression test to verify this exact behavior.

### 9. Testing and Validation

The following Kafka test files cover the implementation:

**`test_kafka_outbox.py`**
- Publishes pending events.
- Schedules retries after publication failures.
- Recovers expired dispatch leases.

**`test_kafka_processor.py`**
- Processes successful claims.
- Handles partial claim failures.
- Handles complete processing failures.
- Prevents duplicate verdict creation on duplicate events.

**`test_kafka_worker.py`**
- Commits offsets after successful processing.
- Retries failed processing and publishes to DLQ.
- Does not commit the original offset when DLQ publication fails.

**`test_api.py`**
- Verifies Kafka dispatcher startup and shutdown.
- Verifies that an in-flight dispatch finishes before dispatcher shutdown.

**Measured validation:**
- Focused Kafka test suite: 12 passed.
- Python compilation: successful.
- Existing Kafka dependency deprecation warnings: 218 warnings in the focused test run.
- Live end-to-end verification: previously confirmed that a submitted claim was processed, a supported verdict with evidence was persisted, and the Kafka offset was committed.

### 10. Important Guarantees and Limitations

**What our implementation provides:**
- Atomic persistence of business records and outbox events.
- Reliable retry of pending outbox events.
- At-least-once event delivery.
- Idempotent protection against duplicate persisted results.
- Retry and dead-letter handling in the Kafka worker.
- Manual offset management.
- Graceful gateway and worker shutdown behavior.

**What it does not guarantee:**
- Exactly-once processing across PostgreSQL and Kafka.
- That every published event has an active consumer.
- Zero duplicates during failures.
- Automatic recovery from every possible infrastructure outage without operational monitoring.

The current worker consumes `claim.submitted`; dedicated consumers for `verdict.issued` and `feedback.given` remain future extensions.

### 11. Interview Explanation

**Short answer:**

"I implemented an event-driven architecture using Kafka alongside RabbitMQ. RabbitMQ handles background commands such as document ingestion, while Kafka carries domain events such as claim submission and verdict generation.

To avoid the dual-write problem, I implemented the transactional outbox pattern using PostgreSQL. A background dispatcher publishes pending events to Kafka, with leases and retry handling.

The Kafka worker uses manual offset commits, retries and a dead-letter topic. I also implemented inbox-based idempotency to protect against duplicate event delivery. Finally, I added graceful shutdown handling and regression tests for in-flight dispatch operations."

**Important interview topics to understand:**
- Kafka topics, partitions and offsets.
- Consumer groups and event replay.
- RabbitMQ versus Kafka.
- Transactional Outbox Pattern.
- Dual-write problem.
- At-least-once versus exactly-once delivery.
- Idempotent consumers and inbox pattern.
- Manual offset commits.
- Retry policies and dead-letter topics.
- Graceful shutdown and cancellation handling.
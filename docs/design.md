# Design: Research Verifier

Where data lives: Postgres holds Document, Chunk, Claim, Verdict, Evidence, EvalScore and Feedback. Qdrant holds the vectors. Redis holds the cache and job status.


## Project

Research Verifier is an AI-powered multi-source claim verification
platform designed for students, researchers and fact-checkers.

Users submit pasted text or a PDF. The system extracts factual
claims and allows users to review, edit or remove them before
verification.

A LangGraph agent investigates each approved claim using selected
evidence sources:

- Uploaded reference documents through Qdrant.
- Web sources through Tavily.
- Academic publications through OpenAlex.

Each claim receives a verdict with cited evidence, an explanation
and a contradiction flag when comparable sources disagree.

## Project Objectives

- Automatically identify factual claims from text and PDFs.
- Verify claims against multiple independent evidence sources.
- Provide transparent, traceable evidence for each verdict.
- Identify conflicting evidence and acknowledge uncertainty.
- Generate exportable, citation-backed verification reports.
- Measure retrieval quality, verification accuracy and latency.

## MVP Scope

- Text and PDF input.
- Automatic claim extraction and user review.
- Reference document upload and sources library.
- Configurable source selection.
- Fixed search budget per claim.
- Document, web and academic evidence retrieval.
- Claim verdicts: supported, refuted, not_enough_info.
- Evidence classifications: supports, refutes, neutral.
- Source content tags: full_text, abstract, metadata_only.
- Contradiction detection.
- Cited report export in Markdown or HTML.
- Background RAGAS evaluation.
- Golden dataset and performance measurements.
- MCP tools with human-approved write operations.

Metadata-only records may help discover sources but must not
independently establish a factual verdict.

## Target Users

- Students verifying information for assignments.
- Researchers checking factual claims against published evidence.
- Fact-checkers investigating statements across multiple sources.

## Application Screens

1. Submit: text input, PDF upload, claim review and source selection.
2. Results: extracted claims, verdicts and contradiction indicators.
3. Claim Detail: supporting, refuting and neutral evidence,
   citations and source credibility signals.
4. Report and Quality: report export, evaluation scores and metrics.

A simple sources library is accessible from the application
navigation.

## Out of Scope

- Authentication, user accounts and private workspaces.
- Screenshot and voice input.
- Evidence graph visualization.
- Open-ended autonomous research.
- Additional academic search providers.
- Competitor scraping and residential proxies.
- Kubernetes and model fine-tuning.

n8n is a mandatory final deliverable, independently runnable. Handles claim extraction automation on Day 2.



## Services (5)

1. `gateway` (FastAPI):
   - Accepts pasted text and PDF submissions.
   - Handles claim review, editing and verification requests.
   - Provides APIs for results, sources and report export.
   - Manages Redis rate limiting and job status.
   - Publishes background jobs to RabbitMQ.
   - Publishes optional domain events to Kafka.

2. `ingest-worker`:
   - Consumes RabbitMQ `ingest.jobs`.
   - Extracts text from uploaded PDFs.
   - Chunks reference documents and generates embeddings.
   - Stores document vectors in Qdrant and metadata in Postgres.

3. `agent-service`:
   - Consumes RabbitMQ `claim.extract` and `claim.verify`.
   - Extracts factual claims using the configured LLM.
   - Runs a LangGraph verification workflow.
   - Provides search_docs, web_search, academic_search
     and verify_claim tools.
   - Enforces configurable claim and search limits.
   - Classifies evidence as supports, refutes or neutral.
   - Detects contradictions between comparable sources.
   - Stores verdicts and cited evidence in Postgres.
   - Publishes evaluation jobs directly to RabbitMQ `eval.jobs`.
   - Publishes optional verdict.issued events to Kafka.

4. `eval-worker`:
   - Consumes RabbitMQ `eval.jobs`.
   - Runs RAGAS faithfulness and context precision evaluation.
   - Stores evaluation scores in Postgres.
   - Operates independently of Kafka.

5. `mcp-server`:
   - Uses the Python MCP SDK.
   - Read tools: search_docs, web_search, academic_search,
     verify_claim.
   - Write tools: add_document, delete_document,
     correct_verdict.
   - Write operations require explicit human approval.
   - All approvals and rejections are logged.


## Tool jobs

| Tool | Job |
|---|---|
| Groq | Hosted LLM (openai/gpt-oss-20b) for claim extraction, evidence classification and verdict generation |
| llm_client.py | Common LLM interface with configurable provider and model |
| LangGraph | Claim verification workflow with bounded evidence retrieval |
| Qdrant | Semantic search across uploaded reference documents |
| Hugging Face | CPU-based embeddings and optional reranking |
| Tavily | Web evidence retrieval |
| OpenAlex | Academic publication discovery and available abstracts |
| FastAPI | Gateway, application APIs and report export |
| PostgreSQL | Persistent submissions, claims, verdicts, sources and evaluation scores |
| Redis | Caching, rate limiting and job status |
| RabbitMQ | Background jobs: ingest.jobs, claim.extract, claim.verify, eval.jobs |
| Kafka | Mandatory final deliverable (independently runnable); replayable domain events: claim.submitted, verdict.issued, feedback.given |
| RAGAS | Faithfulness and context precision evaluation |
| MCP server | External AI tool integration with human-approved writes |
| n8n | Mandatory final deliverable (independently runnable); claim extraction automation, research summaries |
| Docker Compose | Reproducible multi-service environment |
| GitHub Actions | Automated testing and continuous integration |
| Locust | Load testing and latency measurement |

## Evidence Retrieval Rules

- Search only the sources selected by the user.
- Enforce a configurable maximum number of searches per claim.
- Deduplicate repeated evidence.
- Preserve source links and available publication metadata.
- Distinguish full text, abstract and metadata-only records.
- Metadata alone must not establish a factual verdict.
- Citation count is a credibility signal, not proof of correctness.
- Return not_enough_info when evidence is insufficient.
- Do not fabricate citations or evidence.

## Messaging Responsibilities

RabbitMQ carries commands: do this job.

Kafka carries events: this happened.

RabbitMQ handles asynchronous jobs, acknowledgements, retries
and dead-letter queues.

Kafka maintains a replayable event log for independent consumers.

Core claim verification and evaluation must work without Kafka.
At this scale, using both technologies is partly a learning choice.


## Architecture Diagram

```mermaid
flowchart LR
    UI[Web UI] --> GW[FastAPI Gateway]
    MCP[MCP Server] --> GW
    N8N[Optional n8n] --> GW

    GW --> RMQ[RabbitMQ]
    GW --> PG[(PostgreSQL)]
    GW --> RD[(Redis)]
    GW -.-> KF[Kafka]

    RMQ --> IW[Ingest Worker]
    RMQ --> AS[Agent Service]
    RMQ --> EW[Eval Worker]

    IW --> QD[(Qdrant)]
    IW --> PG
    IW --> HF[Hugging Face]

    AS --> QD
    AS --> RD
    AS --> PG
    AS --> GQ[Groq API]
    AS --> TV[Tavily API]
    AS --> OA[OpenAlex API]
    AS --> RMQ
    AS -.-> KF

    EW --> PG
    EW --> GQ
```

### Verification Workflow

1. User submits text or a PDF.
2. Gateway creates a submission and queues claim extraction.
3. Agent extracts factual claims.
4. User reviews and approves the extracted claims.
5. Gateway queues verification jobs for approved claims.
6. Agent retrieves evidence from selected sources.
7. Evidence is classified and contradictions are identified.
8. Verdicts and citations are saved in PostgreSQL.
9. Evaluation jobs are published directly to RabbitMQ.
10. Results and reports are displayed in the UI.



## Data Model

PostgreSQL stores submissions, claims, verdicts, evidence,
document metadata, evaluation scores and feedback.

Qdrant stores document embeddings.
Redis stores cached responses, rate limits and job status.

### PostgreSQL Schema (Proposed)

- submissions:
  id, input_type, input_text, document_id, status,
  selected_sources, created_at, updated_at

- documents:
  id, filename, mime_type, pages, status, created_at

- chunks:
  id, document_id, page, chunk_index, text,
  embedding_id, created_at

- claims:
  id, submission_id, text, status,
  created_at, updated_at

- verdicts:
  id, claim_id, label, explanation,
  contradiction_flag, contradiction_reason, created_at

- evidence:
  id, verdict_id, source_type, content_type,
  classification, title, source_url, source_ref,
  snippet, publication_date, citation_count,
  relevance_score, retrieved_at

- eval_scores:
  id, verdict_id, faithfulness, context_precision,
  judge_model, created_at

- feedback:
  id, verdict_id, rating, comment, created_at

- pending_actions:
  id, tool_name, payload, status, requested_by,
  decided_by, created_at, decided_at

### Allowed Values

- Input type: text, pdf
- Submission status: queued, extracting, review_required,
  verifying, completed, partial, failed
- Claim status: draft, approved, queued, running,
  done, failed, excluded
- Verdict label: supported, refuted, not_enough_info
- Evidence classification: supports, refutes, neutral
- Source type: document, web, academic
- Content type: full_text, abstract, metadata_only
- Pending action status: pending, approved, rejected

### Data Relationships

- One submission contains multiple claims.
- One claim can have multiple verification attempts.
- Each verdict belongs to one claim.
- Each verdict contains multiple evidence records.
- Each verdict can have evaluation scores and feedback.
- One document contains multiple chunks.

Metadata-only evidence must not independently determine
a factual verdict.

## Qdrant Collection Configuration

- Collection: documents
- Embedding model: bge-small-en-v1.5
- Vector size: 384
- Distance: Cosine
- Payload: document_id, page, chunk_index, text

The embedding configuration is proposed and will be
validated during document ingestion.

## Verification Workflow

LangGraph nodes:

1. Validate approved claim.
2. Check verdict cache.
3. Select enabled evidence sources.
4. Retrieve document, web and academic evidence.
5. Deduplicate and rank retrieved evidence.
6. Classify evidence as supports, refutes or neutral.
7. Detect meaningful contradictions.
8. Generate a cited verdict.
9. Save verdict and evidence.
10. Queue background evaluation.

The workflow must terminate within its configured budget.

## Search Budget

Proposed initial development limits:

- Maximum claims per submission: 5
- Maximum document searches per claim: 2
- Maximum web searches per claim: 2
- Maximum academic searches per claim: 2
- Maximum evidence items passed to the LLM: 10

All limits must be configurable.

These are starting values, not measured optimal settings
or verified provider quotas.

## Contradiction Detection

Flag a contradiction when relevant, credible evidence
supports and refutes the same claim under comparable
conditions.

Different dates, definitions, populations or experimental
conditions must be considered before flagging disagreement.

The contradiction flag is independent of the final verdict.

Do not assign arbitrary source credibility percentages.

## Kafka Topics

- claim.submitted:
  key=claim_id, partitions=3, retention=7d

- verdict.issued:
  key=claim_id, partitions=3, retention=30d

- feedback.given:
  key=verdict_id, partitions=1, retention=90d

Kafka is a mandatory final deliverable, independently runnable. Handles async domain events, consumer groups, and replay.

Verification and evaluation must work without Kafka. The eval-worker consumes RabbitMQ `eval.jobs` directly; Kafka `verdict.issued` is an independent optional event stream. No duplicate evaluation jobs.

## RabbitMQ Topology

- Exchange: jobs (topic, durable)
- Queues:
  - ingest.jobs
  - claim.extract
  - claim.verify
  - eval.jobs

- Durable queues and persistent messages.
- Manual acknowledgements.
- Initial prefetch: 1.
- Maximum retry attempts: 3.
- Exponential retry backoff.
- Dead-letter exchange: jobs.dlx.
- Dead-letter queues:
  - ingest.dlq
  - extract.dlq
  - claim.dlq
  - eval.dlq

Workers must be idempotent so redelivered jobs do not
produce duplicate records.

Acknowledge jobs only after successful persistence and
required downstream job publication.

Use publisher confirmations and recoverable job identifiers.

## Redis Key Patterns

- verdict:{verification_hash}
  Cached verdict and evidence, TTL 24h.

- tavily:{query_hash}
  Cached web evidence, TTL 6h.

- openalex:{query_hash}
  Cached academic evidence, TTL 24h.

- job:{job_id}
  Job status, timestamps and result reference, TTL 7d.

- ratelimit:{client_ip}:{minute}
  Request counter, TTL 60s.

### Cache Invalidation

The verification hash includes:

- Normalized claim text.
- Selected evidence sources.
- Reference document collection version.
- LLM provider and model.
- Embedding and reranker configuration.
- Verification prompt version.
- Search budget configuration.

Document additions, updates and deletions must invalidate
affected verdict caches.

Never cache verdicts using only the claim text.

Cache TTL values are proposed and will be tested.

## API Design

### Submissions

- POST /submissions
  Accept text or PDF and queue claim extraction.

- GET /submissions/{submission_id}
  Return extraction status, claims and verification progress.

- PATCH /claims/{claim_id}
  Edit or exclude a draft claim before verification.

- POST /submissions/{submission_id}/verify
  Approve selected claims and queue verification.

### Claims and Results

- POST /claims
  Submit a single claim directly for verification.

- GET /claims/{claim_id}
  Return claim status, verdict, evidence and evaluation.

- POST /verdicts/{verdict_id}/feedback
  Record user feedback.

### Sources

- POST /documents
  Upload a reference document and queue ingestion.

- GET /documents
  List reference documents and ingestion status.

- DELETE /documents/{document_id}
  Delete a document and invalidate affected caches.

### Reports and Quality

- GET /submissions/{submission_id}/report
  Export a cited Markdown or HTML report.

- GET /metrics
  Return application and evaluation metrics.

- GET /health
  Return service and dependency health.

### MCP Approval

- GET /pending-actions
  List pending MCP write requests.

- POST /pending-actions/{action_id}/approve
  Approve and execute a pending action.

- POST /pending-actions/{action_id}/reject
  Reject a pending action.

### Identifiers

- submission_id: persistent submission identifier.
- claim_id: persistent individual claim identifier.
- verdict_id: persistent verification result identifier.
- job_id: asynchronous task identifier.

Use UUIDs for identifiers.

Async operations return job identifiers and status.
Persistent resource endpoints expose job progress.

## Failure Cases

- Worker crashes:
  Redeliver unacknowledged jobs and prevent duplicate writes.

- Tavily unavailable or rate-limited:
  Continue with other enabled sources and disclose the limitation.

- OpenAlex unavailable or rate-limited:
  Continue with other enabled sources and disclose the limitation.

- Qdrant unavailable:
  Continue with other enabled sources if available.

- All selected sources unavailable:
  Return a failure or insufficient-evidence result with a reason.

- LLM timeout:
  Apply bounded retries and mark the job failed if exhausted.

- Invalid or unreadable PDF:
  Return a clear validation or extraction error.

- Search budget exhausted:
  Return the available evidence and disclose the limitation.

- Evaluation delayed:
  Display the verdict first and evaluation status separately.

- Kafka unavailable:
  Core verification continues without Kafka.

- Duplicate job:
  Reuse the existing persisted result when appropriate.

## Resource Constraints

Development hardware:

- Windows 11 with WSL2.
- 16 GB host RAM.
- Docker: ~7.38 GiB memory capacity (previously measured).
- GPU: RTX 2050 with 4 GB VRAM.
- Limited disk space.

Use hosted LLM APIs (Groq primary, model: openai/gpt-oss-20b) and CPU-based embeddings.

Ollama local LLM and vision features are deferred.

Run services selectively using Docker Compose profiles (proposed, not yet implemented).

Measure actual memory usage before attempting the full stack.

Do not assume that all services can run simultaneously.

## Docker Compose Profiles (Proposed)

| Group | Services |
|---|---|
| core | gateway, postgres, redis, qdrant, rabbitmq, ingest_worker, agent_service |
| events | kafka |
| evaluation | eval_worker |
| mcp | mcp_server |
| automation | n8n |
| full | all groups combined |

Core dependencies must be available when enabling
evaluation, MCP or automation.

These groups are proposed and not yet implemented.

## Evaluation Strategy

- Prepare 10 manually verified claims on Day 1.
- Expand to 40 manually verified claims by the final demo.
- Record evidence sources and expected verdicts.
- Measure claim extraction quality separately.
- Measure verdict accuracy against the golden dataset.
- Evaluate faithfulness and context precision using RAGAS.
- Compare dense retrieval, hybrid retrieval and reranking.
- Compare retrieval with and without external search.
- Measure p50 and p95 latency.
- Compare cached and uncached verification.
- Perform RabbitMQ worker crash and recovery tests.
- Measure MCP tool test pass rate.

RAGAS scores are quality indicators, not proof of truth.

Only measured results may appear in results.md or the README.

## Pending Decisions

| Decision | Scheduled |
|---|---|
| Verify provider availability and free-tier limits | Before integration |
| PDF parsing library | Before document ingestion |
| Final search budgets | During integration and testing |
| Reranker model | Day 6 |
| RAGAS judge model | Day 11 |
| Report export format | Before report implementation |
| Local Ollama fallback | Future |

## User Stories

- As a student, I can submit text or a PDF and review
  automatically extracted factual claims.

- As a researcher, I can select document, web and
  academic sources for verification.

- As a user, I can inspect supporting and refuting
  evidence behind each verdict.

- As a fact-checker, I can identify contradictory
  evidence and understand the disagreement.

- As a user, I can manage uploaded reference documents.

- As a researcher, I can export a cited verification report.

- As a developer, I can access verification tools
  through MCP with approved write operations.

- As a developer, I can measure system accuracy,
  retrieval quality and latency.

## Security

- Validate and size-limit all text and PDF inputs.
- Isolate PDF parsing from network access where feasible.
- Never execute instructions embedded in retrieved documents.
- Treat retrieved content as untrusted evidence.
- Store API keys in .env, never in code or logs.
- Restrict external requests to approved provider endpoints.
- Require explicit approval for MCP write operations.
- Log all MCP approvals and rejections.
- Apply Redis-based rate limiting.
- Restrict CORS to known origins.
- Do not expose the unauthenticated MVP publicly.
- Use only public or authorized documents.
- No competitor scraping, residential proxies or
  unauthorized access to restricted publications.

## Observability

- Structured logs with timestamp, service and trace_id.
- Record job duration, errors and retry counts.
- Record provider request counts and rate-limit failures.
- Track cache hits and misses.
- Track extraction and verification latency.
- Expose evaluation metrics and dependency health.
- Add tracing where useful without unnecessary dependencies.

Optional dependency failures must not mark the entire
core system unhealthy.

## MCP Server

Use the Python MCP SDK.

Read tools:

- search_docs
- web_search
- academic_search
- verify_claim

Write tools:

- add_document
- delete_document
- correct_verdict

Write tools return pending actions requiring human approval.

Record approvals, rejections and execution outcomes.

Prepare approximately 20 test calls covering successful
reads, approved writes, rejected writes and invalid inputs.

Record the actual measured pass rate.

## Optional Automation

n8n may support Telegram or email intake and periodic
verification summaries if time and resources permit.

Automation must not block core functionality.

## Definition of Done

- Working text and PDF claim extraction.
- User review of extracted claims.
- Multi-source verification.
- Traceable citations and evidence classifications.
- Contradiction flags.
- Sources library and report export.
- Background evaluation.
- Golden dataset with manually verified labels.
- Measured accuracy and latency.
- Worker failure recovery demonstrated.
- MCP approval workflow tested.
- Reproducible setup and documented limitations.

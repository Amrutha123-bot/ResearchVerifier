# Research Verifier â€” Progress Tracking

**Updated**: 2026-12-14
**Active Plan**: Master Playbook v3.0 (docs/playbook.md)
**Authoritative Design**: docs/design.md
**Decisions Log**: docs/decisions.md
**Learning Notes**: docs/progress.md (LEARNINGS.md is historical)

---

## Sprint Overview

**Timeline**: Day 1 (2026-12-09) â†’ Day 15 (2026-12-23)
**Current Day**: Day 1 completion (documentation and validation)
**Goal**: AI-powered multi-source claim verification platform

---

## Day-by-Day Progress

### Day 1 â€” Foundation (2026-12-09 to 2026-12-14)

| Task | Status | Verified | Notes |
|------|--------|----------|-------|
| Development environment setup | âœ… Done | Yes | Windows 11, WSL2, Docker Desktop |
| Git repository | âœ… Done | Yes | GitHub repo created, cloned |
| Groq connectivity | âœ… Done | Yes | API tested, openai/gpt-oss-20b |
| Tavily connectivity | âœ… Done | Yes | API tested via scripts/test_tavily.py |
| OpenAlex initial connectivity | âœ… Done | Yes | API tested via scripts/test_openalex.py |
| PostgreSQL independent test | âœ… Done | Yes | Container health check passed |
| Redis independent test | âœ… Done | Yes | Container health check passed |
| RabbitMQ independent test | âœ… Done | Yes | Container health check passed |
| Qdrant independent test | âœ… Done | Yes | Container health check passed |
| FastAPI dependency health test | âœ… Done | Yes | Import test passed |
| Original architecture drafted | âœ… Done | Yes | docs/design.md created |
| Competitor intelligence archived | âœ… Done | Yes | Moved to docs/archive/ |
| Original golden dataset restored | âœ… Done | Yes | golden_set.csv with 10 claims |
| n8n Compose configuration present | âœ… Done | Yes | In docker-compose.yml |
| Finalize active documentation | ðŸ”„ In Progress | â€” | CLAUDE.md, AGENTS.md, GEMINI.md, design.md, decisions.md updated |
| Record progress and learning backlogs | ðŸ”„ In Progress | â€” | Progress tracker created; LEARNINGS.md retained as historical |
| Validate golden dataset | â³ Pending | No | pdfplumber unavailable; source validation deferred to Day 4 |
| Final Day 1 commit | â³ Pending | â€” | After documentation complete |

**Day 1 Completion**: 13/17 tasks verified complete. 4 tasks pending (all documentation/validation).

---

### Day 2 â€” n8n and Groq (Planned)

| Task | Status | Notes |
|------|--------|-------|
| Start and validate n8n | â³ Planned | n8n in docker-compose.yml, runtime validation needed |
| Configure Groq credentials securely | â³ Planned | .env configured, test in n8n |
| Build claim extraction workflow | â³ Planned | n8n workflow calling Groq API |
| Define structured JSON output | â³ Planned | Claim extraction schema |
| Test three sample inputs | â³ Planned | From golden_set.csv |
| Test invalid input and malformed output | â³ Planned | Error handling |
| Export workflow without secrets | â³ Planned | n8n workflow export |

---

### Day 3 â€” FastAPI and PostgreSQL (Planned)

| Task | Status | Notes |
|------|--------|-------|
| Database models and schemas | â³ Planned | SQLAlchemy models per design.md |
| Persistent submissions and claims | â³ Planned | CRUD operations |
| Claim review and approval endpoints | â³ Planned | PATCH /claims/{id}, POST /submissions/{id}/verify |
| Results and job status endpoints | â³ Planned | GET /claims/{id}, GET /submissions/{id} |
| Gateway Dockerfile | â³ Planned | Multi-stage build |
| API and database tests | â³ Planned | pytest with test database |

---

### Days 4-15 â€” Remaining Sprint (Planned)

Per Master Playbook v3.0 checklist:
- **Day 4**: Evidence Collection (PDF extraction, Tavily, OpenAlex, golden set â†’ 20)
- **Day 5**: Qdrant and RAG (chunking, embeddings, indexing, retrieval, golden set â†’ 30)
- **Day 6**: LangGraph Agent (workflow, tools, verdicts, contradictions, baseline eval, golden set â†’ 40)
- **Day 7**: Redis (caching, rate limiting, job status, latency measurement)
- **Day 8**: RabbitMQ Workers (async ingestion/verification, idempotency, DLQ)
- **Day 9**: Chaos Test (worker crash recovery, poison messages, provider failures)
- **Day 10**: Kafka Events (broker, producers/consumers, replay, core survives Kafka failure)
- **Day 11**: RAGAS Evaluation (eval_worker, faithfulness, context precision, metrics endpoint)
- **Day 12**: MCP Server (read tools, write tools with approval, audit logs, ~20 tests)
- **Day 13**: Optimization (vision deferred, n8n assistant, ablation, real users)
- **Day 14**: Load Test, CI, Deployment (Locust, GitHub Actions, demo)
- **Day 15**: Final Delivery (e2e validation, measured results, docs, video, resume)

---

## Conceptual Learning Backlogs

### Completed Learning (Day 1)
- Docker images vs containers distinction
- Basic Docker Compose service definitions
- Groq API integration pattern
- Tavily/OpenAlex API structures
- Repository scaffolding with service separation

### Pending Learning (Carried Forward)
- [ ] Docker theoretical understanding (networking, volumes, healthchecks)
- [ ] Account-specific provider quota verification (Groq, Tavily, OpenAlex)
- [ ] Ollama hardware feasibility (4 GB VRAM constraint)
- [ ] PDF text extraction libraries comparison (Day 4)
- [ ] LangGraph state management patterns (Day 6)
- [ ] RabbitMQ message acknowledgment and DLQ patterns (Day 8)
- [ ] Kafka consumer groups and offset management (Day 10)
- [ ] RAGAS metric internals and judge model selection (Day 11)
- [ ] MCP protocol and approval workflow design (Day 12)

---

## Metrics & Measurements Recorded

| Metric | Value | Date | Context |
|--------|-------|------|---------|
| Docker memory capacity | ~7.38 GiB | 2026-12-09 | Measured via Docker Desktop |
| Host RAM | 16 GB | 2026-12-14 | System specification |
| GPU VRAM | 4 GB | 2026-12-14 | RTX 2050 |
| Groq model | openai/gpt-oss-20b | 2026-12-09 | Free tier tested |
| Golden dataset size | 30 claims | 2026-12-17 | Current dataset; source validation pending |
| PDF documents indexed | 2 | 2026-12-17 | 67 pages, 66 chunks/vectors |
| Embedding dimensions | 384 | 2026-12-17 | BGE-small-en-v1.5 |
| Chunk configuration | 500 / 50 tokens | 2026-12-17 | Chunk size / overlap |
| Full regression tests | 236 passed | 2026-12-18 | 0 failures |

---

## Blockers & Risks

| Blocker | Impact | Mitigation | Target Resolution |
|---------|--------|------------|-------------------|
| pdfplumber not installed | Golden dataset source validation pending | Install on Day 4 during PDF ingestion work | Day 4 |
| Provider quota unverified | Rate limits may affect testing | Verify before integration per dev rules | Day 2-3 |
| 7.38 GiB Docker limit | Full stack may not run simultaneously | Use profiles; defer Kafka to Day 10 | Ongoing |
| Ollama deferred | No local LLM fallback | Groq primary; document limitation | Sprint end |

---

## File Index (Key Deliverables)

| File | Purpose | Status |
|------|---------|--------|
| docs/design.md | Technical architecture | âœ… Current |
| docs/decisions.md | Architecture decision log | âœ… Current (17 decisions) |
| docs/playbook.md | Master Playbook v3.0 | âœ… Current (local changes) |
| docs/progress.md | This file | âœ… Created |
| docs/handoff.md | Original project reference | âœ… Archived |
| LEARNINGS.md | Historical learning notes | âœ… Current (Day 1) |
| golden_set.csv | 10 test claims | âœ… Structurally valid |
| docker-compose.yml | Infrastructure | âœ… Core + n8n |
| .env.example | Config template | âœ… Current |
| CLAUDE.md / AGENTS.md / GEMINI.md | Agent instructions | âœ… Updated |

---

## Next Actions (Priority Order)

1. **Complete Day 1 documentation** â€” Finalize all .md files, commit playbook.md changes
2. **Validate golden dataset** â€” Install pdfplumber on Day 4, verify 10 claims against PDFs
3. **Day 2 kickoff** â€” Start n8n runtime validation, build Groq extraction workflow
4. **Provider quota check** â€” Verify Groq, Tavily, OpenAlex free-tier limits
## Day 2 - n8n and Groq Integration

### Implementation
- n8n installed and running locally through Docker.
- Groq Header Auth credential configured.
- Model: openai/gpt-oss-20b.
- Manual claim extraction workflow implemented.
- Input validation and structured JSON validation implemented.
- Maximum 5 claims and 10000 input characters.
- Workflow exported to workflows/claim_extraction.json.

### Test Results
- Normal factual claims: 3/3 extracted - PASS.
- Facts and opinions: 2 factual claims - PASS.
- Claim limit: 5 claims from 6 - PASS.
- No factual claims: empty array - PASS.
- Empty input and malformed JSON tests: user reports completed.

### Learning Backlog
- [ ] n8n architecture, nodes and workflow execution.
- [ ] HTTP methods, headers and request bodies.
- [ ] REST APIs and Bearer authentication.
- [ ] Groq API and LLM inference.
- [ ] System prompts and user prompts.
- [ ] Temperature and token limits.
- [ ] JSON serialization and parsing.
- [ ] JavaScript expressions and optional chaining.
- [ ] Input validation and error handling.
- [ ] Structured LLM output validation.
- [ ] Workflow export and credential security.

### Limitations
- Exact Groq free-tier quotas remain unverified.
- Workflow is manually triggered; backend integration pending.
- Exported credentials must be configured on another instance.
- n8n image version pinning remains pending.
- Golden dataset source validation deferred to Day 4.

---

## Day 3 - FastAPI Backend and PostgreSQL Persistence

**Date:** 2026-12-16

### Implementation
- Implemented SQLAlchemy database engine and session management.
- Implemented nine PostgreSQL database models.
- Added UUID identifiers, enums, foreign keys, indexes and relationships.
- Implemented Pydantic request and response schemas.
- Implemented FastAPI application factory and lifespan management.
- Implemented submission creation and retrieval.
- Implemented manual claim creation, editing, exclusion and restoration.
- Implemented claim approval with atomic transactions and idempotency.
- Implemented latest verdict and evidence retrieval.
- Enforced maximum claim count and input validation.
- Added isolated PostgreSQL test database with transaction rollback.
- Implemented Docker gateway with non-root execution.
- Optimized Docker dependency layer caching.
- Increased package download timeout and retry configuration.

### API Endpoints Implemented

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | API information |
| GET | /health | Infrastructure health |
| POST | /submissions | Create submission |
| GET | /submissions/{id} | Retrieve submission and claims |
| POST | /submissions/{id}/claims | Create manual claims |
| PATCH | /claims/{id} | Edit, exclude or restore claim |
| GET | /claims/{id} | Retrieve claim, latest verdict and evidence |
| POST | /submissions/{id}/verify | Approve selected claims |

### Test Results

| Metric | Result |
|---|---|
| Database and schema tests | 52 passed |
| API integration tests | 45 passed |
| Full regression suite | 97 passed |
| Failed tests | 0 |
| Warnings | 1 |
| Full regression execution time | 4.17 seconds |
| Test success rate | 100% |
| Successful Docker build time | 131.8 seconds |
| Running Compose containers | 6 |
| Live health endpoint | HTTP 200 OK |

### Infrastructure Verification
- PostgreSQL: Healthy.
- Redis: Healthy.
- RabbitMQ: Healthy.
- Qdrant: Healthy.
- FastAPI gateway: Running and responding.
- n8n: Running.

### Problems Encountered and Resolved
- Invalid foreign-key test data.
- Duplicate foreign-key tests.
- Test database isolation issues.
- Application lifespan and test initialization issues.
- Claim approval transaction and idempotency issues.
- Docker package download timeout.
- Inefficient Docker dependency layer ordering.

### Learning Backlog
- [ ] SQLAlchemy ORM internals.
- [ ] Database connection pooling.
- [ ] PostgreSQL relationships and indexes.
- [ ] UUID identifiers.
- [ ] Pydantic validation and serialization.
- [ ] FastAPI dependency injection.
- [ ] Application lifecycle management.
- [ ] REST API design and HTTP status codes.
- [ ] Database transactions and rollback.
- [ ] Atomicity and idempotency.
- [ ] Row-level locking and concurrency.
- [ ] Pytest fixtures and integration testing.
- [ ] Test database isolation and savepoints.
- [ ] Docker layer caching and build optimization.

### Limitations and Pending Work
- Starlette/httpx dependency deprecation warning remains.
- Concurrent request behaviour has not been tested directly.
- PDF ingestion and extraction are not implemented.
- Claim extraction workflow is not yet integrated with the backend.
- Claim approval does not yet dispatch verification jobs.
- Actual AI verdict generation and evidence retrieval remain pending.
- Provider-specific free-tier quotas remain unverified.
- Golden dataset source validation remains pending.
- Dependency version pinning and Compose profiles require further work.

## Day 4 - PDF Ingestion, Embeddings and Qdrant Retrieval

**Date:** 2026-12-17

### Implementation
- Implemented PDF text extraction with page-level processing.
- Implemented document chunking using a chunk size of 500 tokens and 50-token overlap.
- Integrated Hugging Face `BAAI/bge-small-en-v1.5` embedding model.
- Configured 384-dimensional normalized embeddings.
- Implemented Qdrant vector storage and semantic retrieval.
- Implemented PDF indexing into PostgreSQL and Qdrant.
- Stored document and page metadata alongside indexed chunks.
- Implemented reusable embedding, chunking and retrieval modules.
- Added command-line support for indexing and searching documents through `scripts/rv.py`.

### Test Results

| Metric | Result |
|---|---|
| Full regression suite | 186 passed |
| Failed tests | 0 |
| Embedding dimensions | 384 |
| Chunk size | 500 tokens |
| Chunk overlap | 50 tokens |
| PDF documents indexed | 2 |
| Total PDF pages processed | 67 |
| Total indexed chunks/vectors | 66 |
| Retrieval implementation | Completed |
| Test success rate | 100% |

### Document Indexing Results

| Document | Pages | Indexed Chunks |
|---|---:|---:|
| demo1.pdf | 20 | 18 |
| demo2.pdf | 47 | 48 |
| **Total** | **67** | **66** |

### Problems Encountered and Resolved
- Implemented page-level PDF extraction to preserve source references.
- Addressed chunking requirements for long documents.
- Configured embedding output to match Qdrant's 384-dimensional vector size.
- Integrated document indexing with PostgreSQL and Qdrant.
- Added and tested the document retrieval pipeline.

### Learning Backlog
- [ ] PDF parsing and text extraction internals.
- [ ] Tokenization and token-based chunking.
- [ ] Chunk size and overlap trade-offs.
- [ ] Embeddings and vector representations.
- [ ] BGE embedding model architecture.
- [ ] Vector normalization.
- [ ] Cosine similarity and semantic search.
- [ ] Qdrant collections, points and payloads.
- [ ] Vector indexing and metadata filtering.
- [ ] Retrieval quality evaluation.
- [ ] PostgreSQL and Qdrant data coordination.

### Limitations and Pending Work
- Retrieval relevance has not yet been evaluated against a formal question-answer test set.
- Tavily web retrieval integration remains pending.
- OpenAlex academic retrieval integration remains pending.
- PDF ingestion is not yet connected to an asynchronous RabbitMQ worker.
- Hybrid retrieval and reranking remain pending.
- Golden dataset source validation remains pending.
- Document retrieval is connected to the LLM-based verification service.
- LangGraph workflow integration remains pending.
- Full live Qdrant-to-Groq end-to-end validation remains pending; automated tests use mocked retrieval and LLM responses.


## Day 5 - Centralized LLM Client and Evidence-Based Claim Verification

**Date:** 2026-12-18

### Implementation
- Implemented a centralized LLM client in `common/llm_client.py` to provide a reusable interface for communicating with hosted language models.
- Integrated the Groq API using the Groq Python SDK.
- Configured the LLM provider and model through environment variables, including `LLM_PROVIDER`, `GROQ_MODEL` and `GROQ_API_KEY`.
- Configured `openai/gpt-oss-20b` as the default Groq model.
- Implemented environment-variable loading from the project's `.env` file.
- Added configuration validation to handle missing API keys and unsupported LLM providers.
- Implemented API error handling to convert provider failures into clear runtime errors.
- Added response validation to ensure the LLM returns usable text.
- Successfully tested a real Groq API request.
- Implemented a reusable document retrieval wrapper in `services/agent_service/retrieval.py`, reusing the existing semantic retrieval module.
- Connected retrieved document evidence to the claim verification service.
- Implemented `verify_claim()` in `services/agent_service/verification.py` to process claims using retrieved document evidence and the configured LLM.
- Designed an evidence-grounded system prompt instructing the LLM to use only the supplied evidence and treat retrieved content as untrusted data.
- Implemented structured verification verdicts:
  - `supported`
  - `refuted`
  - `not_enough_info`
- Configured the LLM to return structured JSON containing the verdict, explanation and confidence.
- Implemented JSON parsing and validation of the LLM response.
- Added validation for retrieved evidence, including text, document ID, page number and chunk index.
- Added validation for verdict labels, explanations and confidence values.
- Preserved the original retrieved evidence and source metadata in the final verification result.
- Implemented a fallback response when no relevant document evidence is retrieved, avoiding an unnecessary LLM API call.

### Test Results

| Metric | Result |
|---|---|
| Focused LLM client tests | Completed |
| Focused retrieval tests | Completed |
| Focused verification tests | 28 passed |
| Full regression suite | 236 passed |
| Failed tests | 0 |
| Test success rate | 100% |
| Real Groq API test | Successful |
| Default Groq model | `openai/gpt-oss-20b` |
| Structured verdict validation | Implemented |
| Invalid JSON handling | Implemented |
| Invalid confidence handling | Implemented |
| Empty evidence handling | Implemented |
| LLM API failure handling | Implemented |

**Testing note:** The 236 passing automated tests include mocked retrieval and LLM interactions. The real Groq API was tested separately. A complete live Qdrant-to-Groq end-to-end verification test has not yet been established.

### Problems Encountered and Resolved
- Centralized LLM communication to avoid duplicating provider-specific API logic across services.
- Configured environment-based API credentials and model selection instead of hardcoding sensitive values.
- Handled missing API configuration and unsupported provider settings.
- Addressed API response failures and empty LLM responses.
- Implemented JSON parsing and validation to prevent malformed model responses from being accepted.
- Added strict verdict validation to prevent unsupported verdict labels.
- Added confidence validation to reject invalid values, including booleans, out-of-range numbers, NaN and infinity.
- Added retrieved evidence validation to prevent incomplete or invalid source information from reaching the verification prompt.
- Implemented an early return when retrieval produces no evidence, avoiding unnecessary LLM calls.
- Added automated tests for successful verification, invalid inputs, malformed responses and API failures.

### Learning Backlog
- [ ] Large Language Models and hosted inference APIs.
- [ ] Groq API architecture and chat completions.
- [ ] Groq SDK and API request lifecycle.
- [ ] Environment variables and secure API key management.
- [ ] System and user message roles.
- [ ] Prompt engineering for evidence-grounded verification.
- [ ] Structured JSON output from LLMs.
- [ ] JSON parsing, schema validation and error handling.
- [ ] Prompt injection risks and handling untrusted retrieved evidence.
- [ ] Retrieval-Augmented Generation (RAG) workflow.
- [ ] Connecting vector retrieval with LLM inference.
- [ ] Verdict classification and confidence interpretation.
- [ ] Unit testing with mocks and patched dependencies.
- [ ] Testing external API integrations.
- [ ] Separation of reusable services and application-specific logic.

### Limitations and Pending Work
- LangGraph agent state and workflow implementation remain pending.
- Conditional routing between document retrieval, web retrieval and verification remains pending.
- Tavily web evidence integration remains pending.
- OpenAlex academic retrieval integration remains pending.
- Hybrid retrieval and reranking remain pending.
- Retrieval relevance has not yet been evaluated against a formal question-answer test set.
- Baseline claim-verification accuracy has not yet been measured.
- Full live Qdrant-to-Groq end-to-end validation remains pending.
- LLM confidence values are model-reported estimates and have not been calibrated.
- Verification currently uses retrieved document evidence; web evidence is not yet integrated.
- Background RAGAS evaluation remains pending.



## Day 6 - LangGraph Agent, Hybrid Retrieval and Baseline Evaluation

**Date:** 2026-12-20

### Implementation

#### LangGraph Agent Workflow

- Implemented the LangGraph-based verification workflow in `services/agent_service/graph.py`.
- Defined a shared `AgentState` in `services/agent_service/state.py`.
- Implemented state fields for claims, evidence, document IDs, verdicts, explanations, confidence and web search status.
- Implemented the document retrieval node.
- Implemented the claim verification node.
- Implemented the Tavily web search node.
- Connected the nodes using LangGraph edges.
- Implemented conditional routing based on verification results.
- Configured the agent to perform web searches when document evidence is insufficient.
- Implemented a search-attempt flag to prevent repeated web searches.
- Preserved document evidence when web search fails.
- Added limited-evidence reporting when web search is unsuccessful.

#### Hybrid Document Retrieval

- Implemented hybrid retrieval in `common/hybrid_retrieval.py`.
- Combined dense semantic retrieval from Qdrant with BM25 keyword retrieval.
- Implemented keyword retrieval in `common/keyword_retrieval.py`.
- Implemented text tokenization for BM25.
- Implemented Reciprocal Rank Fusion (RRF) to combine retrieval rankings.
- Merged duplicate evidence using document ID, page number and chunk index.
- Preserved retrieval source information.
- Added document-specific filtering.
- Added validation for invalid queries and retrieval limits.
- Updated the agent retrieval service to use hybrid retrieval.

#### Cross-Encoder Reranking

- Integrated a Hugging Face cross-encoder reranker.
- Configured `cross-encoder/ms-marco-MiniLM-L-6-v2` as the reranking model.
- Implemented reusable model loading in `common/reranker.py`.
- Used `lru_cache` to avoid repeatedly loading the model.
- Configured CPU-based reranking.
- Implemented evidence scoring in `common/rerank.py`.
- Sorted evidence according to reranking scores.
- Preserved original retrieval metadata and scores.
- Added validation for mismatched reranker score counts.
- Added handling for empty retrieval results.

#### Tavily Web Search Integration

- Implemented Tavily integration in `services/agent_service/web_search.py`.
- Loaded API credentials using the `TAVILY_API_KEY` environment variable.
- Implemented validation for missing API credentials.
- Configured basic web search with a configurable result limit.
- Normalized web search results into the evidence format.
- Included source titles, URLs, content and relevance scores.
- Implemented filtering for blocked social media domains.
- Added handling for unsuccessful and empty web searches.
- Preserved document evidence during web search failures.
- Prevented repeated searches after a failed attempt.

#### Evidence-Based Verification Improvements

- Updated verification to support both document and web evidence.
- Added validation for web evidence URLs.
- Preserved document-specific source metadata validation.
- Updated verification prompts to include web source information.
- Maintained structured verdict, explanation and confidence validation.
- Preserved the existing three verdict categories:
  - supported
  - refuted
  - not_enough_info
- Added limited-evidence explanations when web search is unavailable.

#### Baseline Evaluation

- Prepared a golden dataset containing 30 hand-verified claims.
- Validated claim labels against the source document.
- Recorded expected evidence pages.
- Implemented the baseline evaluation script.
- Evaluated the document-only verification pipeline.
- Measured classification accuracy.
- Calculated precision, recall and F1 scores.
- Generated a confusion matrix.
- Measured average verification latency.
- Measured expected-page retrieval success.
- Saved individual prediction results and the evaluation summary.

### Verification Pipeline

1. Receive the claim.
2. Retrieve dense semantic evidence from Qdrant.
3. Retrieve keyword evidence using BM25.
4. Combine rankings using Reciprocal Rank Fusion.
5. Rerank evidence using the cross-encoder.
6. Verify the claim using the configured LLM.
7. Perform Tavily web search if evidence is insufficient.
8. Verify again using available evidence.
9. Return the final verdict and explanation.

Web search is attempted at most once per graph execution.

### Test Results

| Test category | Result |
|---|---|
| Agent graph tests | 4 passed |
| Hybrid retrieval tests | 14 passed |
| Reranking tests | 13 passed |
| Tavily web search tests | 7 passed |
| Verification tests | 34 passed |
| Full regression suite | 280 passed |
| Failed tests | 0 |
| Test errors | 0 |
| Full suite runtime | 24.02 seconds |

**Testing note:** Automated tests include mocked external
dependencies. Passing tests do not independently establish
live API reliability or general verification accuracy.

### Baseline Evaluation Results

| Metric | Result |
|---|---|
| Golden-set claims | 30 |
| Correct predictions | 30 |
| Incorrect predictions | 0 |
| Accuracy | 100% |
| Macro F1 | 1.0 |
| Mean latency | 12.22 seconds |
| Expected-page retrieval hits | 30/30 |
| Evaluation errors | 0 |

#### Golden Dataset Distribution

| Verdict | Claims |
|---|---:|
| Supported | 25 |
| Refuted | 4 |
| Not enough information | 1 |
| Total | 30 |

**Evaluation note:** These results apply only to the current
30-claim document-only baseline. All claims originate from
one PDF. The dataset is small and class-imbalanced, so the
results must not be presented as general system accuracy.

### Problems Encountered and Resolved

- Identified a potential repeated-search loop when routing
  depended on whether web search returned usable evidence.
- Changed routing to use `web_search_attempted` instead of
  `web_search_used`.
- Ensured that unsuccessful web searches preserve existing
  document evidence.
- Added limited-evidence reporting after unsuccessful searches.
- Updated tests to distinguish attempted searches from
  successful searches.
- Added a regression test for web search exceptions.
- Added reranker output-length validation to prevent silent
  truncation caused by mismatched prediction scores.
- Removed an unexpected UTF-8 BOM from the retrieval module.
- Investigated PostgreSQL test setup errors caused by a
  missing TEST_POSTGRES_URL environment variable.
- Confirmed that the isolated verifier_test database existed.
- Restored the test connection using the existing database
  configuration with the test database name.
- Successfully reran the complete regression suite.

### Main Files

- services/agent_service/graph.py
- services/agent_service/state.py
- services/agent_service/nodes.py
- services/agent_service/retrieval.py
- services/agent_service/verification.py
- services/agent_service/web_search.py
- common/hybrid_retrieval.py
- common/keyword_retrieval.py
- common/rerank.py
- common/reranker.py
- evaluate_baseline.py
- requirements.txt

### Automated Test Files

- tests/test_agent_graph.py
- tests/test_hybrid_retrieval.py
- tests/test_rerank.py
- tests/test_web_search.py
- tests/test_retrieval.py
- tests/test_verification.py

### Evaluation Artifacts

- data/golden_set.csv
- results/baseline_document_only.csv
- results/baseline_summary.txt
- GOLDEN_SET_VALIDATION.md

### Learning Backlog

- [ ] LangGraph architecture and state management.
- [ ] StateGraph nodes, edges and conditional routing.
- [ ] Agent execution lifecycle.
- [ ] Dense semantic retrieval and vector similarity.
- [ ] BM25 keyword retrieval and relevance scoring.
- [ ] Hybrid retrieval strategies.
- [ ] Reciprocal Rank Fusion mathematics.
- [ ] Cross-encoder architecture and reranking.
- [ ] Bi-encoder versus cross-encoder differences.
- [ ] Model caching using Python decorators.
- [ ] Tavily API request lifecycle.
- [ ] Web evidence normalization and source filtering.
- [ ] Agent fallback and failure recovery.
- [ ] Retrieval evaluation and expected-page accuracy.
- [ ] Precision, recall, F1 and confusion matrices.
- [ ] Baseline latency measurement.
- [ ] Mocking external services in automated tests.
- [ ] PostgreSQL test database isolation.

### Limitations and Pending Work

- Full retrieval ablation remains pending.
- Golden dataset must eventually expand to 40 claims.
- Evaluation across multiple source documents remains pending.
- Class imbalance in the current golden dataset remains.
- LLM confidence values have not been calibrated.
- RAGAS evaluation remains pending.
- Redis caching and cache invalidation remain pending.
- RabbitMQ asynchronous processing remains pending.
- Kafka event integration remains pending.
- MCP server integration remains pending.
- End-to-end distributed failure testing remains pending.
- Final documentation review and Git checkpoint remain pending.

## Day 7 - Redis Integration, Verdict Caching and Rate Limiting

**Date:** 2026-12-21

### Implementation

#### Redis Connectivity and Configuration

- Implemented reusable Redis connectivity in `common/redis_client.py`.
- Created a centralized Redis client initialization function.
- Configured Redis response decoding using `decode_responses=True`.
- Configured connection timeout and socket timeout settings.
- Implemented a reusable Redis health-check function.
- Integrated Redis configuration with the centralized application configuration.
- Added configurable rate-limit settings.
- Configured the default rate limit to 10 requests per client IP.
- Configured the rate-limit time window to 60 seconds.
- Added positive-integer validation for rate-limit configuration values.
- Updated `.env` and `.env.example` with the required configuration.
- Verified Redis connectivity using the Redis PING command.

#### Redis-Based Verdict Caching

- Implemented Redis-based caching for verification results.
- Integrated caching into the existing claim-verification workflow.
- Implemented cache key generation using verification-related inputs.
- Ensured different models produce different cache keys.
- Ensured different prompt versions produce different cache keys.
- Ensured different evidence produces different cache keys.
- Implemented cache-hit handling to reuse previously stored verification results.
- Implemented cache-miss handling to continue with the normal verification process.
- Added fallback behavior when Redis read operations fail.
- Ensured Redis write failures do not interrupt the verification process.
- Implemented handling for corrupted cache entries.
- Ensured invalid LLM responses are not stored in the cache.
- Added automated tests for cache hits, cache misses and failure scenarios.

#### Redis-Based API Rate Limiting

- Implemented a reusable rate limiter in `common/rate_limiter.py`.
- Integrated the rate limiter with the centralized Redis client.
- Implemented request counting using Redis `INCR`.
- Used a Redis Lua script to perform request counting and expiry configuration atomically.
- Configured the expiry operation to execute only when a new rate-limit counter is created.
- Implemented client-IP-based rate-limit keys.
- Configured a limit of 10 requests per client IP within a 60-second fixed window.
- Implemented automatic expiration of rate-limit counters using Redis `EXPIRE`.
- Ensured that concurrent requests share the same Redis counter for a client IP.
- Implemented a reusable `check_rate_limit()` function.
- Returned `True` when the client is within the configured request limit.
- Returned `False` when the client exceeds the configured request limit.

#### FastAPI Rate-Limiting Middleware

- Integrated Redis-based rate limiting into the FastAPI gateway.
- Implemented HTTP middleware to intercept incoming requests.
- Added rate limiting for `/claims` and `/submissions` routes.
- Included nested routes under the protected route prefixes.
- Excluded unrelated routes from rate-limit enforcement.
- Extracted the client IP from the incoming request.
- Used `run_in_threadpool()` to execute the synchronous Redis rate-limiter operation without blocking the asynchronous request middleware.
- Implemented HTTP 429 responses when a client exceeds the configured request limit.
- Added a clear error response for rate-limited requests.
- Implemented Redis failure handling in the middleware.
- Configured fail-closed behavior when Redis is unavailable.
- Returned HTTP 503 when the rate limiter cannot access Redis.
- Ensured requests continue to the API when the rate limiter approves them.

#### Automated Rate-Limiter Testing

- Created unit tests for the Redis rate-limiting logic.
- Mocked Redis-dependent rate-limiter behavior for isolated unit testing.
- Verified that the first 10 requests are allowed.
- Verified that the 11th request is blocked.
- Verified that different client IPs maintain independent rate-limit counters.
- Added middleware tests for allowed requests.
- Added middleware tests for rate-limited requests.
- Added middleware tests for Redis connection failures.
- Verified the expected HTTP status codes and response messages.
- Used unique test client IP addresses to prevent rate-limit counters from interfering with unrelated API tests.

#### Real Redis Integration Testing

- Created `scripts/test_real_rate_limiter.py` to validate the rate limiter against an actual Redis instance.
- Used a dedicated test IP address for integration testing.
- Cleared the test counter before executing the test.
- Sent 10 sequential requests through the real rate-limiter implementation.
- Verified that all 10 requests were allowed.
- Sent an additional request.
- Verified that the 11th request was blocked.
- Retrieved the remaining Redis key TTL.
- Verified that the rate-limit key had an expiry configured within the expected 60-second window.
- Added cleanup logic to remove the temporary Redis test key.
- Successfully completed the real Redis integration test.

#### Concurrent Rate-Limiter Testing

- Created `scripts/test_rate_limiter_concurrency.py` to validate concurrent request handling.
- Used Python's `ThreadPoolExecutor` to generate concurrent requests.
- Configured 50 total requests.
- Configured 20 worker threads.
- Used a dedicated test IP address.
- Cleared the Redis counter before starting the test.
- Sent all 50 requests concurrently through the actual rate-limiter implementation.
- Collected the results of all requests.
- Calculated the number of allowed and blocked requests.
- Retrieved the final Redis request counter.
- Verified that exactly 10 requests were allowed.
- Verified that the remaining 40 requests were blocked.
- Verified that Redis recorded all 50 requests.
- Added cleanup logic to remove the temporary Redis test key.
- Successfully completed the concurrent request test.

#### Test Isolation and Regression Improvements

- Identified rate-limit counter interference between API tests.
- Updated the test client fixture in `tests/conftest.py`.
- Generated a unique loopback client IP for each test client.
- Ensured that API tests do not share rate-limit counters unintentionally.
- Preserved the existing API test behavior.
- Successfully reran the API test suite after updating test isolation.
- Successfully reran the complete automated regression suite.

### Redis Rate-Limiting Workflow

1. Receive an incoming HTTP request.
2. Check whether the requested route requires rate limiting.
3. Extract the client IP address.
4. Execute the rate-limiter function through the thread pool.
5. Connect to Redis using the reusable Redis client.
6. Generate a rate-limit key using the client IP.
7. Execute the Redis Lua script.
8. Atomically increment the request counter.
9. Set the 60-second expiry when the counter is first created.
10. Compare the request count with the configured maximum.
11. Allow the request when the count is within the limit.
12. Return HTTP 429 when the request limit is exceeded.
13. Return HTTP 503 if Redis is unavailable.
14. Continue normal FastAPI request processing when the request is allowed.

### Test Results

| Test category | Result |
|---|---:|
| Rate limiter unit tests | 3 passed |
| Rate-limit middleware tests | 3 passed |
| Real Redis integration test | Passed |
| Concurrent rate-limiter test | Passed |
| API regression tests | 45 passed |
| Full automated regression suite | 320 passed |
| Failed tests | 0 |
| Full suite errors | 0 |

#### Real Redis Integration Test Results

| Validation | Result |
|---|---|
| First 10 requests | Allowed |
| 11th request | Blocked |
| Redis expiry | 60 seconds observed |
| Temporary test key cleanup | Successful |

#### Concurrent Request Test Results

| Metric | Result |
|---|---:|
| Total requests | 50 |
| Worker threads | 20 |
| Allowed requests | 10 |
| Blocked requests | 40 |
| Final Redis counter | 50 |

**Testing note:** The rate-limiter integration and concurrency tests used a real Redis instance. The concurrency test validates correctness for 50 requests using 20 worker threads. It does not establish production-scale throughput or capacity.

The automated regression suite includes tests with mocked external dependencies. Passing automated tests do not independently establish live API reliability or production readiness.

### Problems Encountered and Resolved

- Identified interference between rate-limit counters and existing API tests.
- Investigated why API tests could affect one another when they shared the same client IP.
- Updated the test client fixture to generate a unique loopback IP address for each test.
- Ensured rate-limit counters are isolated between test cases.
- Reran the API regression suite and confirmed that all 45 tests passed.
- Identified the need to prevent Redis operations from blocking asynchronous FastAPI middleware.
- Used `run_in_threadpool()` to execute the synchronous rate-limiter operation.
- Implemented explicit Redis failure handling in the middleware.
- Ensured that Redis failures return HTTP 503 instead of silently allowing requests.
- Used Redis Lua scripting to keep request counting and initial expiry configuration atomic.
- Validated concurrent request counting using 50 requests and 20 worker threads.
- Confirmed that Redis recorded all requests and enforced the configured limit correctly.

### Main Files

- common/config.py
- common/redis_client.py
- common/rate_limiter.py
- services/gateway/main.py
- tests/conftest.py
- common/verification_cache.py
- requirements.txt

### Automated Test Files

- tests/test_rate_limiter.py
- tests/test_rate_limit_middleware.py
- tests/test_verification.py
- tests/test_api.py

### Integration and Validation Scripts

- scripts/test_real_rate_limiter.py
- scripts/test_rate_limiter_concurrency.py

### Learning Backlog

- [ ] Redis architecture and in-memory data structures.
- [ ] Redis strings, hashes, lists, sets and sorted sets.
- [ ] Redis persistence mechanisms: RDB and AOF.
- [ ] Redis eviction policies and memory management.
- [ ] Cache-aside architecture and caching strategies.
- [ ] Cache key design and cache consistency.
- [ ] Cache invalidation strategies.
- [ ] TTL and key expiration behavior.
- [ ] Atomic Redis operations.
- [ ] Redis Lua scripting and execution.
- [ ] Rate-limiting algorithms.
- [ ] Fixed-window versus sliding-window rate limiting.
- [ ] Token bucket and leaky bucket algorithms.
- [ ] Redis connection pooling.
- [ ] Redis failure recovery and resilience.
- [ ] Synchronous versus asynchronous Redis clients.
- [ ] Thread pools and asynchronous request processing.
- [ ] Rate limiting behind reverse proxies and trusted client IP handling.
- [ ] Distributed rate limiting across multiple application instances.
- [ ] Testing concurrent requests and race conditions.

### Limitations and Pending Work

- Redis verdict-cache TTL and expiration behavior still require dedicated validation.
- Cache invalidation behavior remains to be tested.
- Cache concurrency and consistency testing remain pending.
- Redis job-status integration requires verification.
- Redis connection failure and recovery require end-to-end testing.
- Production reverse-proxy handling and trusted client IP configuration require review.
- Rate-limiter behavior has not yet been benchmarked under production-scale load.
- Redis conceptual learning remains incomplete.
- RabbitMQ asynchronous processing remains pending.
- Kafka event integration remains pending.
- MCP server integration remains pending.
- End-to-end distributed failure testing remains pending.
- Final documentation review and Git checkpoint remain pending.

### Next Milestone

Continue Redis Integration and Validation.

- Verify verdict-cache TTL and expiration.
- Test cache invalidation.
- Test cache concurrency and consistency.
- Verify Redis job-status integration.
- Test Redis connection failure and recovery.
- Review production rate-limiting behavior behind a reverse proxy.
- Complete Redis conceptual learning.
- Update project documentation and create a Git checkpoint.

### Checkpoint Status

Redis connectivity, verdict caching and API rate limiting have been implemented.

The rate limiter uses an atomic Redis Lua script to count requests and configure expiration. FastAPI middleware enforces the configured limit on protected routes and returns appropriate HTTP responses.

The real Redis integration test successfully verified the 10-request limit and Redis key expiration. The concurrent test successfully processed 50 requests using 20 worker threads, allowing exactly 10 and blocking 40.

The complete automated regression suite passed with 320 tests and zero failures.

Redis integration is partially complete. Cache expiration, invalidation, concurrency, job-status integration, recovery testing and conceptual learning remain pending.

The project will proceed to RabbitMQ only after the required Redis validation tasks have been completed.
## Day 7 â€” Redis Final Checkpoint (2026-12-22)

### Implementation
- [x] Redis connection pooling.
- [x] Verdict caching with TTL.
- [x] Tavily evidence caching.
- [x] Atomic Lua-based rate limiting.
- [x] FastAPI rate-limit middleware.

### Conceptual Learning
- [x] Redis caching and TTL.
- [x] Connection pooling.
- [x] Eviction and persistence concepts.
- [x] Rate limiting and concurrent requests.
- [x] Graceful degradation and failure handling.

### Validation
- [x] Full regression suite: 326 tests passed.
- [x] Real Redis rate-limit validation.
- [x] Concurrent test: 10 allowed, 40 blocked.
- [x] Local cache performance benchmark.

### Remaining Backlog
- [ ] Production-scale performance testing.
- [ ] Reverse-proxy and trusted IP configuration.
- [ ] End-to-end distributed failure testing.
- [ ] Redis job-status integration verification.

### Next Milestone
Day 8 â€” RabbitMQ producers, consumers and asynchronous jobs.

This checkpoint supersedes earlier Redis status summaries.



## Day 8 — RabbitMQ Integration and Asynchronous PDF Ingestion

**Date:** 2026-12-25

### Implementation

#### RabbitMQ Infrastructure and Queue Configuration

- Integrated RabbitMQ into the Docker Compose application environment.
- Configured a durable `document_ingestion` queue.
- Created a durable direct dead-letter exchange.
- Created a durable `document_ingestion_dlq` dead-letter queue.
- Configured the ingestion queue with dead-letter exchange and routing-key arguments.
- Configured the dead-letter routing key as `document_ingestion_dlq`.
- Verified RabbitMQ service health.
- Verified that the ingestion worker successfully connects to RabbitMQ and consumes messages.

#### Reliable Message Publishing

- Implemented document-ingestion message publishing.
- Configured persistent message delivery using `delivery_mode=2`.
- Enabled publisher confirmations.
- Configured mandatory message publishing to detect unroutable messages.
- Integrated message publishing into the PDF upload workflow.
- Configured the upload endpoint to publish ingestion jobs after the document database record is committed.
- Executed synchronous RabbitMQ publishing through FastAPI's `run_in_threadpool()` to avoid blocking asynchronous request handling.

#### PDF Upload and Asynchronous Processing

- Implemented PDF upload validation.
- Validated the PDF file extension.
- Validated the PDF magic header (`%PDF-`).
- Added non-empty file validation.
- Configured a maximum upload size of 25 MB.
- Stored uploaded PDFs using UUID-based filenames.
- Created document database records with an initial `queued` status.
- Published document-ingestion jobs to RabbitMQ.
- Returned HTTP 202 after successful job publication.
- Separated document upload acceptance from background PDF processing.
- Configured the worker to process documents independently of the gateway request lifecycle.

#### Worker Consumer and Message Acknowledgement

- Implemented the RabbitMQ ingestion worker.
- Configured manual message acknowledgement using `auto_ack=False`.
- Configured consumer prefetch count to 1.
- Implemented JSON message parsing.
- Added document UUID validation.
- Added upload-directory path validation.
- Verified that the referenced PDF exists before processing.
- Retrieved the corresponding document record from PostgreSQL.
- Updated document processing status to `indexing`.
- Invoked the PDF indexing pipeline.
- Updated the document status after successful indexing.
- Implemented ACK handling after successful processing.
- Implemented NACK handling with `requeue=False` when processing fails.
- Routed rejected messages to the configured dead-letter queue.

#### PDF Indexing and Vector Storage

- Integrated the RabbitMQ worker with the existing PDF indexing pipeline.
- Updated the indexer to accept an optional database document ID.
- Passed the database document ID from the worker into the indexing operation.
- Preserved the existing document parsing, chunking and embedding workflow.
- Stored document chunks and embeddings in the existing storage infrastructure.
- Verified successful indexing using PostgreSQL and Qdrant.

#### Upload Failure-Handling Improvements

- Implemented conditional document-status updates after message-publishing failures.
- Prevented the gateway from overwriting a worker status that had already advanced beyond `queued`.
- Preserved uploaded PDF files when a database record had already been committed.
- Avoided deleting source PDFs after uncertain message-publishing outcomes.
- Added automated regression tests for upload status preservation and queue-publishing failure handling.

#### Docker and Model Configuration

- Configured the local Hugging Face embedding model directory.
- Configured `EMBEDDING_MODEL_PATH` for the gateway and ingestion worker.
- Mounted the local embedding model directory into both containers as read-only.
- Kept the model weights outside Git using `.gitignore`.
- Validated the Docker Compose configuration.
- Successfully built the gateway Docker image.
- Successfully built the ingest-worker Docker image.

### RabbitMQ Ingestion Workflow

1. Receive a PDF upload request through FastAPI.
2. Validate the uploaded PDF file.
3. Generate a UUID-based filename.
4. Store the uploaded PDF in the shared uploads directory.
5. Create and commit the document database record with `queued` status.
6. Publish a persistent ingestion message to RabbitMQ.
7. Confirm successful message publishing.
8. Return HTTP 202 with the document ID.
9. The RabbitMQ worker receives the ingestion message.
10. Validate the message and document UUID.
11. Verify that the PDF exists within the permitted uploads directory.
12. Retrieve the document record from PostgreSQL.
13. Change the document status to `indexing`.
14. Execute PDF parsing, chunking and embedding.
15. Store document chunks and vectors.
16. Update the document status after successful indexing.
17. ACK the RabbitMQ message.
18. If processing fails, NACK the message without requeue.
19. RabbitMQ routes the rejected message to the configured DLQ.

### Dead-Letter Queue Validation

- Published a controlled test message referencing a deliberately nonexistent PDF.
- Used a UUID that did not correspond to a PostgreSQL document record.
- Verified that the worker logged a `FileNotFoundError`.
- Verified that the worker rejected the message without requeue.
- Verified that the dead-letter queue count increased from 2 to 3.
- Verified that the ingestion queue had 0 ready messages and 0 unacknowledged messages after the test.
- Preserved all three messages in the DLQ.

**Testing limitation:** This test validates message rejection and dead-letter routing. It does not validate bounded retries, backoff or worker-crash recovery.

### Automated Test Results

| Test category | Result |
|---|---:|
| PDF upload regression tests | 2 passed |
| API regression suite | 47 passed |
| Full automated regression suite | 328 passed |
| Full regression suite duration | 30.22 seconds |
| Failed tests | 0 |
| Docker Compose configuration validation | Passed |
| Gateway Docker image build | Passed |
| Ingest-worker Docker image build | Passed |

**Testing note:** The 328-test result is the recorded full regression run after the RabbitMQ changes. Docker image builds confirm successful image construction, not complete production runtime validation.

### End-to-End Ingestion Validation

| Validation | Observed result |
|---|---|
| PDF upload | Successful |
| HTTP response | 202 Accepted |
| PostgreSQL document status | `indexed` |
| Pages processed | 20 |
| Document chunks | 18 |
| Qdrant vectors | 18 |
| Worker execution | Successful |
| RabbitMQ message acknowledgement | Successful |

### Problems Encountered and Resolved

- Improved upload handling to avoid overwriting document status after a worker had already started processing.
- Added conditional status updates when message publishing fails.
- Preserved uploaded source files when the document database record had already been committed.
- Added regression coverage for upload status preservation.
- Verified that the worker rejects invalid or missing PDF paths.
- Verified that rejected messages reach the configured dead-letter queue.
- Kept local embedding model weights outside Git while making them available to Docker containers.
- Rebuilt the gateway and ingestion worker images after the implementation changes.

### Main Files

- common/mq.py
- common/embeddings.py
- common/chunking.py
- common/config.py
- services/gateway/main.py
- services/gateway/routers/documents.py
- services/ingest_worker/worker.py
- services/ingest_worker/indexer.py
- docker-compose.yml
- .gitignore
- requirements.txt

### Automated Test Files

- tests/test_api.py
- tests/conftest.py

### Learning Backlog

- [ ] RabbitMQ architecture and message brokers.
- [ ] Exchanges, queues and bindings.
- [ ] Direct, fanout, topic and headers exchanges.
- [ ] Producers and consumers.
- [ ] Persistent messages and durable queues.
- [ ] Publisher confirms and mandatory publishing.
- [ ] Manual ACK, NACK and message rejection.
- [ ] Prefetch count and consumer fairness.
- [ ] Dead-letter exchanges and dead-letter queues.
- [ ] Message redelivery and delivery guarantees.
- [ ] At-most-once, at-least-once and exactly-once processing concepts.
- [ ] Idempotent message processing.
- [ ] Retry queues, TTL and exponential backoff.
- [ ] Worker concurrency and competing consumers.
- [ ] RabbitMQ connection recovery.
- [ ] Database transactions and the transactional outbox pattern.
- [ ] RabbitMQ versus Kafka and their different responsibilities.
- [ ] Monitoring queue depth, consumers and unacknowledged messages.

### Limitations and Pending Work

- Duplicate-delivery/idempotency handling has not been implemented and validated.
- Worker crash/restart recovery has not been tested.
- Bounded retries and exponential backoff have not been implemented.
- The current failure path sends rejected messages directly to the DLQ.
- The database-commit-to-message-publish gap still requires transactional outbox handling.
- Provider failure and rate-limit recovery remain pending.
- Asynchronous claim verification and verdict persistence remain pending.
- The two earlier failed PDF jobs have not been conclusively diagnosed.
- Embedding model provisioning for a separate production deployment remains unresolved.
- RabbitMQ conceptual learning remains incomplete.
- Production monitoring and distributed failure testing remain pending.

### Next Milestone

Day 9 — Reliability Engineering.

- Implement idempotent duplicate-delivery handling.
- Test safe processing after duplicate message delivery.
- Implement bounded retries and exponential backoff.
- Validate worker crash/restart recovery.
- Perform controlled chaos testing.
- Investigate transactional outbox implementation.
- Test provider failures and recovery.
- Verify that no document or job is silently lost during failure scenarios.

### Checkpoint Status

RabbitMQ-based asynchronous PDF ingestion has been implemented and validated locally.

The gateway accepts PDF uploads, stores document records, publishes persistent RabbitMQ jobs and returns HTTP 202. The ingestion worker processes documents using manual acknowledgement and updates document indexing status.

A successful end-to-end test verified a 20-page PDF, 18 PostgreSQL chunks and 18 Qdrant vectors. A controlled failure test verified dead-letter routing.

The full automated regression suite passed with 328 tests. Docker Compose configuration validation and both Docker image builds also succeeded.

**Day 8 outcome: Core RabbitMQ integration is complete and closed. Advanced reliability engineering remains assigned to Day 9.**

### Git Checkpoint

- [ ] Review the complete Git diff.
- [ ] Verify that `.env` and local model weights are excluded.
- [ ] Commit the reviewed Day 8 implementation and documentation.

## Day 9 — Reliability Engineering

Date: 2026-12-26

### Implemented

- Bounded retries with delayed retry queues.
- Dead-letter queue handling.
- Database-backed document leases.
- Duplicate-processing protection.
- Lease recovery after worker termination.
- Dedicated delayed lease recovery queue.

### Validation

- Ingestion worker tests: 10 passed.
- Full regression suite: 355 passed.
- Python compilation: PASS.
- Controlled worker crash recovery: PASS.
- RabbitMQ message redelivery: PASS.
- Active lease duplicate protection: PASS.
- Expired lease reclamation: PASS.

### Pending Work

- Real Qdrant indexing crash recovery.
- End-to-end retry queue validation.
- Transactional outbox implementation.
- Provider failure and rate-limit recovery.
- Production monitoring and failure testing.
- Production deployment and real-user validation.

### Learning

- RabbitMQ redelivery and acknowledgement.
- Database isolation for failure testing.
- Lease ownership and recovery.
- Idempotent processing.

### Checkpoint

Day 9 core worker reliability implementation is complete.
Advanced failure scenarios remain pending.

Next milestone: Day 10 — Kafka integration.


## Day 9 — Detailed Reliability Engineering Record

Date: 2026-12-26

### Implementation

#### RabbitMQ Retry Mechanism

- Implemented bounded retry handling for failed ingestion jobs.
- Configured delayed retry queues.
- Configured retry delays of 10, 30 and 60 seconds.
- Preserved dead-letter routing for exhausted retries.
- Reduced the risk of immediate repeated processing failures.

#### Database-Backed Document Leases

- Implemented document lease acquisition before processing.
- Configured a 300-second lease duration.
- Added lease ownership protection.
- Prevented concurrent workers from claiming an actively leased document.
- Implemented expired lease reclamation.
- Added ownership checks when updating document processing status.

#### Worker Crash Recovery

- Implemented a dedicated delayed lease recovery queue.
- Configured the recovery delay to 310 seconds.
- Prevented active lease conflicts from unnecessarily exhausting retries.
- Implemented acknowledgement after confirmed recovery publishing.
- Implemented negative acknowledgement and requeue when recovery publishing fails.

#### Controlled Chaos Testing

- Created an isolated PostgreSQL database named verifier_chaos.
- Created a separate worker crash-testing harness.
- Terminated the worker after document lease acquisition.
- Verified RabbitMQ message redelivery.
- Verified active lease protection.
- Simulated lease expiration.
- Verified successful lease reclamation using stubbed indexing.
- Cleaned up temporary test documents and test files.

### Reliability Workflow

1. Receive an ingestion message from RabbitMQ.
2. Validate the message and document reference.
3. Attempt to acquire the document lease.
4. Prevent duplicate processing when an active lease exists.
5. Process the document after acquiring the lease.
6. Update the document status using lease ownership protection.
7. Acknowledge successfully processed messages.
8. Route retryable failures through delayed retry queues.
9. Route exhausted failures to the dead-letter queue.
10. Recover abandoned processing jobs after lease expiration.

### Automated Test Results

| Test category | Result |
|---|---:|
| Ingestion worker tests | 10 passed |
| Full regression suite | 355 passed |
| Python compilation | Passed |
| Controlled crash recovery | Passed |
| RabbitMQ redelivery | Passed |
| Active lease protection | Passed |
| Expired lease reclamation | Passed |

### Crash Recovery Experiment

| Validation | Observed result |
|---|---|
| Worker termination | Successful |
| RabbitMQ redelivery | Successful |
| Duplicate processing protection | Successful |
| Simulated lease expiration | Successful |
| Lease reclamation | Successful |
| Final document status | indexed |
| Processing attempts | 2 |
| Indexing implementation | Stubbed |
| Temporary data cleanup | Temporary RabbitMQ queue removed; isolated verifier_chaos document and empty PDF fixture remain |

### Problems Encountered and Resolved

- Addressed duplicate message delivery using database-backed leases.
- Protected document status updates through lease ownership checks.
- Addressed abandoned processing jobs through lease reclamation.
- Introduced delayed recovery for documents with active leases.
- Isolated chaos testing from the normal application database.
- Preserved existing dead-letter queue messages during testing.

### Main Files

- common/mq.py
- common/document_leases.py
- services/ingest_worker/worker.py
- tests/test_ingest_worker.py
- chaos_worker_process.py
- docs/results.md
- docs/progress.md

### Learning Backlog

- [ ] At-least-once delivery guarantees.
- [ ] Idempotent message processing.
- [ ] Distributed worker coordination.
- [ ] Database lease ownership and fencing.
- [ ] Retry queues and delayed processing.
- [ ] Dead-letter queue recovery.
- [ ] Transactional outbox pattern.
- [ ] Distributed failure testing.
- [ ] Worker crash recovery strategies.
- [ ] Monitoring and alerting for failed jobs.

### Limitations and Pending Work

- Real Qdrant indexing crash recovery remains unverified.
- Lease expiration was simulated during the experiment.
- Full end-to-end retry queue recovery remains unverified.
- Transactional outbox implementation is present; further operational and failure-path validation remains pending.
- Provider failure and rate-limit recovery remain pending.
- Production monitoring remains pending.
- Production deployment and real-user validation remain pending.
- The crash harness requires test document recreation before reuse.

### Checkpoint Status

Core worker reliability mechanisms have been implemented and
validated locally through automated tests and a controlled
crash recovery experiment.

The full regression suite passed with 355 tests.

The crash recovery experiment used stubbed indexing and
simulated lease expiration. Therefore, complete production
reliability has not yet been established.

### Next Milestone

Day 10 - Kafka Integration.



---

## Day 9 ? Complete Engineering Record
Date: 2026-12-27

This record supplements the earlier Day 9 entry and documents the implementation, reasoning, project benefits and validation evidence.

### 1. Objective

Make PDF ingestion more reliable when messages are duplicated, temporary failures occur, or a worker crashes.

The reliability work focuses on:
- Durable recording of pending ingestion events.
- Safe coordination between multiple workers.
- Controlled retries and dead-letter routing.
- Recovery of documents abandoned by crashed workers.
- Isolated failure testing.

### 2. Implementation changes

#### A. Transactional outbox ? common/outbox.py

Implemented `dispatch_one`.

How it works:
1. Generates a unique dispatcher owner token.
2. Selects the oldest eligible pending event.
3. Uses `FOR UPDATE SKIP LOCKED` to coordinate concurrent dispatchers.
4. Places a 60-second lock on the event.
5. Publishes supported `document.ingestion.requested` events to RabbitMQ.
6. Marks successfully published events as published.
7. Records publishing errors and schedules another attempt after 10 seconds.

Why it was added:
A database transaction and a RabbitMQ publish are separate operations. If the application fails between them, a document could be recorded without its ingestion message being published. The outbox stores the pending event durably so it can be dispatched later.

Important limitation:
Publishing can succeed while the subsequent database update fails. The event may then be published again. This is at-least-once delivery, not exactly-once delivery. Consumers must tolerate duplicates.

#### B. Database-backed document leases ? common/document_leases.py

Implemented:
- `claim_document`
- `renew_document_lease`
- `finish_document`

How it works:
- A worker atomically claims a document and receives a unique owner token.
- The default lease lasts 300 seconds.
- Another worker cannot claim a document with an active lease.
- An expired lease can be reclaimed.
- Only the current owner with an active lease can renew or finish processing.
- Successful finalization clears the lease fields.

Why it was added:
If a worker crashes, a document must not remain permanently stuck in `indexing`. Leases allow another worker to recover abandoned work while protecting against concurrent processing.

#### C. RabbitMQ topology and publishing ? common/mq.py

Added or extended ingestion, delayed retry and lease-recovery queue handling.

Configuration:
- Retry delays: 10, 30 and 60 seconds.
- Document lease duration: 300 seconds.
- Delayed lease recovery: 310 seconds.
- Worker prefetch: 1.
- Manual message acknowledgement.

Why it was added:
Temporary errors should not cause immediate repeated processing. Delayed queues give the system time before another attempt. The separate lease-recovery path avoids consuming the normal retry budget just because another worker currently owns the document.

#### D. Worker reliability ? services/ingest_worker/worker.py

The worker now:
- Validates message payloads and retry metadata.
- Validates document IDs and PDF paths.
- Rejects paths outside the shared uploads directory.
- Checks whether a document is already indexed.
- Acquires a document lease before indexing.
- Finalizes a document only while it owns an active lease.
- Schedules delayed recovery for active-lease conflicts.
- Publishes retry messages before acknowledging originals.
- Routes permanent failures and exhausted retries to the dead-letter route.
- Requeues the original message if retry or recovery publishing fails.

Why it was added:
These controls protect the ingestion pipeline from duplicate delivery, unsafe file references, concurrent processing and worker failure.

Important limitation:
A retry publish can succeed while a later database update fails. This can result in duplicate retry messages. Lease protection and idempotent processing remain important.

#### E. Error classification ? services/ingest_worker/errors.py

Introduced explicit lease-related errors and retryability classification.

Why it was added:
An active lease conflict is different from a temporary indexing failure or a permanent invalid-input failure. Classifying errors allows the worker to choose an appropriate recovery action.

#### F. Database and migration support

Related changes include:
- `common/models.py`
- `common/schemas.py`
- `alembic.ini`
- `migrations/`

These support the document-processing and outbox state used by the reliability workflow.

A migration file was created. Applying database migrations is a separate operation and was not part of this validation.

#### G. Gateway, parsing and indexing integration

The current working-tree changes also include:
- `services/gateway/main.py`
- `services/gateway/routers/documents.py`
- `services/ingest_worker/indexer.py`
- `services/ingest_worker/pdf_parser.py`
- `common/embeddings.py`
- `requirements.txt`

These files contain related API, ingestion, parsing, indexing, embedding, schema or dependency changes. Their detailed line-level behavior has not been separately documented in this reliability record.

### 3. End-to-end workflow

1. The gateway accepts a PDF upload and records the document and ingestion event.
2. The outbox dispatcher claims a pending event.
3. The dispatcher publishes the ingestion job to RabbitMQ.
4. The worker receives the message without automatic acknowledgement.
5. The worker validates the payload and file path.
6. The worker attempts to acquire a document lease.
7. If another worker owns an active lease, delayed recovery is scheduled.
8. If the claim succeeds, PDF indexing begins.
9. The worker finalizes the document only if it still owns the lease.
10. Retryable failures are published to delayed retry queues.
11. Permanent failures or exhausted retries are routed to the dead-letter queue.
12. If a worker crashes before acknowledging a message, RabbitMQ can redeliver it. The lease protects against immediate duplicate processing; recovery can reclaim the document after expiry.

### 4. Tests and validation

| Test or validation | Why it was performed | Result |
|---|---|---|
| Ingestion worker automated tests | Exercise worker processing and failure paths | 10 passed; previously recorded, not rerun in this session |
| Full regression suite | Check broader application compatibility | 355 passed; previously recorded, not rerun in this session |
| Python compilation | Detect syntax and compilation errors | Previously recorded PASS |
| RabbitMQ redelivery chaos test | Verify unacknowledged message redelivery after consumer disconnect | PASS |
| Controlled worker crash experiment | Verify worker termination, redelivery, lease protection and recovery | PASS on 2026-12-27 |
| Git status and diff inspection | Identify current modified and new files | 15 tracked files modified; 11 untracked entries |

#### RabbitMQ redelivery experiment

Purpose:
Verify that a message is not lost when a consumer disconnects before acknowledging it.

Observed:
1. Worker received a message.
2. Worker disconnected without acknowledging it.
3. RabbitMQ redelivered the message.
4. The redelivered message was acknowledged.

Result: PASS.

The test used a unique temporary queue. Existing dead-letter messages were not touched.

#### Controlled worker crash experiment

Purpose:
Test whether the application can recover a document after its worker process terminates.

Observed:
1. Application worker acquired the document lease.
2. Worker process was forcibly terminated.
3. RabbitMQ redelivered the unacknowledged message.
4. Active lease prevented immediate duplicate processing.
5. Test lease expiry was simulated.
6. Recovery processing completed.
7. Final document status: `indexed`.
8. Processing attempts: 2.

Result: PASS for the tested crash recovery and lease-protection flow.

#### Test isolation

- The experiment used the dedicated `verifier_chaos` database.
- It did not use or alter `verifier_test`.
- The temporary RabbitMQ queue was cleaned up.
- The isolated test document remains in `verifier_chaos`.
- The empty PDF fixture remains on disk.
- Existing RabbitMQ dead-letter messages were not consumed, purged or modified.
- The crash harness stubs `index_pdf`; real PDF indexing was not performed.

Database-backed pytest tests were not rerun during this session because the existing test setup can create and drop schema in `verifier_test`.

### 5. Project benefits

| Improvement | Benefit to Research Verifier |
|---|---|
| Transactional outbox | Preserves pending ingestion events for later publishing |
| Database leases | Coordinates workers and protects documents from concurrent processing |
| Lease expiry and recovery | Provides a recovery path for abandoned jobs |
| Delayed retry queues | Avoids immediate repeated failures |
| Dead-letter routing | Separates permanent and exhausted failures |
| Error classification | Applies different recovery strategies to different failures |
| Manual acknowledgements | Allows acknowledgement after successful processing or safe scheduling |
| Processing-attempt tracking | Makes processing history easier to inspect |

These changes strengthen the ingestion pipeline. They do not establish production-grade exactly-once processing.

### 6. Remaining limitations

- Real Qdrant indexing recovery after worker termination is unverified.
- The crash experiment used an empty PDF fixture and stubbed indexing.
- Lease expiry was simulated instead of waiting 300 seconds.
- Full end-to-end delayed retry queue recovery remains unverified.
- Outbox failure and concurrent-dispatcher runtime tests remain pending.
- Duplicate delivery remains possible by design.
- Provider failure and rate-limit recovery remain pending.
- Production monitoring, deployment and real-user validation remain pending.
- The crash harness requires test document recreation before reuse.

### 7. Day 9 status

#### Implementation
- [x] RabbitMQ ingestion and retry topology.
- [x] Delayed retry handling.
- [x] Dead-letter routing.
- [x] Database-backed document leases.
- [x] Lease ownership protection.
- [x] Expired lease reclamation.
- [x] Delayed lease recovery.
- [x] Transactional outbox implementation.
- [x] Worker crash-recovery safeguards.
- [x] Isolated chaos-test harnesses.

#### Learning
- [x] Retry, acknowledgement and redelivery concepts introduced.
- [x] Lease ownership and recovery concepts introduced.
- [ ] Independently explain at-least-once delivery and duplicate handling.
- [ ] Explain the outbox publishing/database failure window.
- [ ] Explain lease expiry and stale-worker protection independently.

#### Validation
- [x] Previously recorded automated test evidence reviewed.
- [x] RabbitMQ redelivery chaos test passed.
- [x] 27 December controlled worker crash-recovery experiment passed.
- [x] Results record updated.
- [ ] Real Qdrant crash-recovery validation.
- [ ] Full retry and outbox failure-path runtime validation.

### 8. Next milestone

Day 10 ? Kafka integration.

Kafka will carry replayable domain events such as `claim.submitted`, `verdict.issued` and `feedback.given`. RabbitMQ remains responsible for background jobs such as ingestion and evaluation. The distinction between event streams and work queues is part of the project architecture.

## 9. Day 10 - Kafka Integration

### 1. Objective

Introduce event-driven communication using Kafka while retaining
RabbitMQ for background job processing.

The objective is to improve service decoupling, event reliability,
replayability and failure recovery.

### 2. Architecture implemented

Kafka domain events:

- claim.submitted: emitted when a claim is submitted.
- verdict.issued: emitted when a verdict is persisted.
- feedback.given: emitted when user feedback is recorded.

RabbitMQ continues to handle document ingestion and evaluation jobs.

Kafka currently has a dedicated consumer for claim.submitted.
The other two events are published for future subscribers.

### 3. Implementation details

#### Transactional Kafka outbox

- Persist business records and corresponding events in one database transaction.
- Store pending events in PostgreSQL.
- Dispatch events using a background publisher.
- Use database row locking with SKIP LOCKED.
- Track publication attempts and lease expiration.
- Retry failed publications.

#### Kafka producer

- Require broker acknowledgements using acks=all.
- Configure publication retries and timeouts.
- Wait for publication confirmation before marking events published.
- Close producer resources during graceful shutdown.

#### Kafka consumer

- Consume claim.submitted events.
- Execute the claim verification workflow.
- Persist verdicts and supporting evidence.
- Commit offsets after successful processing.
- Retry failed processing.
- Route exhausted failures to a dead-letter topic.

#### Idempotency

- Maintain a processed-event inbox in PostgreSQL.
- Check event IDs before processing.
- Protect persisted results against duplicate event delivery.
- Record processed events alongside business changes.

### 4. Problems encountered and fixes

#### Problem 1: Database and Kafka dual-write failure

A database transaction and Kafka publication cannot be committed
atomically through the existing application workflow.

A failure between these operations could leave a saved claim
without its corresponding published event.

Fix:
Implemented the transactional outbox pattern with persistent
pending events and retry handling.

#### Problem 2: Duplicate event delivery

A publisher may receive broker acknowledgement and crash before
marking the outbox event as published.

This can cause the event to be published again.

Fix:
Implemented inbox-based idempotency and database protections
against duplicate persisted verdicts.

#### Problem 3: Gateway shutdown race

Cancelling the asynchronous dispatcher does not automatically
stop an operation running in a worker thread.

Closing the Kafka producer too early could interrupt publication.

Fix:
Used asyncio.shield() and waited for in-flight dispatch operations
to complete before closing the producer.

Added a regression test for this shutdown behavior.

### 5. Validation and measured results

Focused Kafka test suite:

- Kafka outbox tests: 3 passed.
- Kafka processor tests: 4 passed.
- Kafka worker tests: 3 passed.
- Gateway lifecycle tests: 2 passed.
- Total: 12 passed.
- Execution time: 28.33 seconds.
- Dependency deprecation warnings: 218.
- Python compilation: PASS.

Live end-to-end validation previously confirmed:

1. Claim submitted through the gateway.
2. Kafka event consumed by the worker.
3. LangGraph verification workflow executed.
4. Supported verdict generated.
5. Ten evidence items persisted.
6. Kafka offset committed.

### 6. Project benefits

| Improvement | Benefit |
|---|---|
| Kafka event streaming | Replayable domain events |
| Transactional outbox | Reduces lost-event risk |
| Inbox idempotency | Protects against duplicate persisted results |
| Manual offset commits | Prevents premature acknowledgement |
| Retry handling | Recovers from temporary failures |
| Dead-letter topic | Isolates exhausted processing failures |
| Graceful shutdown | Protects in-flight publication |

### 7. Remaining limitations

- Exactly-once processing is not guaranteed.
- Duplicate event delivery remains possible.
- Concurrent duplicate events may execute the graph more than once.
- Dedicated consumers for verdict.issued and feedback.given remain pending.
- Kafka dependency deprecation warnings remain.
- Production monitoring and deployment validation remain pending.

### 8. Day 10 status

#### Implementation

- [x] Kafka producer integration.
- [x] Transactional Kafka outbox.
- [x] Outbox retry and lease recovery.
- [x] Claim submission consumer.
- [x] Inbox-based idempotency.
- [x] Manual offset management.
- [x] Retry and dead-letter handling.
- [x] Graceful dispatcher shutdown.

#### Learning

- [x] Detailed Kafka notes added to LEARNINGS.md.
- [x] Kafka and RabbitMQ architectural roles documented.
- [ ] Independently explain Kafka partitions and offsets.
- [ ] Explain consumer groups and event replay.
- [ ] Explain the transactional outbox failure window.
- [ ] Explain at-least-once delivery and idempotency.

#### Validation

- [x] Twelve focused Kafka tests passed.
- [x] Python compilation successful.
- [x] Live end-to-end claim processing previously validated.
- [x] In-flight shutdown regression test passed.
- [ ] Production monitoring and deployment audit.

### 9. Next milestone

Day 11 - RAGAS evaluation and metrics validation.

Review the existing evaluation implementation before adding
new functionality. Reuse completed work and measure actual
evaluation quality, latency and failure behavior.

## Day 11 - RAGAS Evaluation and Metrics

### 1. Objective and planned work

The objective of Day 11 was to introduce asynchronous evaluation of
generated verdicts using RAGAS.

The verification API should return its verdict without waiting for
evaluation. A separate evaluation worker should calculate quality
metrics and persist them for later inspection.

Required metrics:

- Faithfulness: measures whether the generated response is supported
  by the retrieved evidence.
- Context Precision: measures whether retrieved contexts are relevant
  to the claim and response.

Planned architecture:

1. A claim is submitted through the gateway.
2. Kafka processes the claim-submitted event.
3. The verification workflow generates a verdict and evidence.
4. A transactional outbox event requests evaluation.
5. The gateway dispatcher publishes the evaluation job to RabbitMQ.
6. The evaluation worker consumes the job.
7. RAGAS calls the configured LLM judge.
8. Evaluation scores are persisted in PostgreSQL.
9. Scores can be inspected independently of the original API request.

The implementation was designed to reuse the existing Groq
configuration, PostgreSQL models, RabbitMQ infrastructure and
transactional outbox rather than introduce duplicate infrastructure.

### 2. Initial investigation and implementation design

Before writing additional code, the existing evaluation-related
implementation and installed RAGAS version were inspected.

Findings:

- RAGAS version: 0.4.4.
- Metrics available:
  - ragas.metrics.collections.Faithfulness
  - ragas.metrics.collections.ContextPrecisionWithoutReference
- Evaluation API: ascore(user_input, response, retrieved_contexts).
- Existing Groq configuration was available through common.llm_client.py.
- The existing GROQ_API_KEY and GROQ_MODEL settings could be reused.
- Evidence records already contained snippets and source metadata.
- EvalScore was the persistence model for evaluation results.

The evaluator was designed to load the claim, verdict and evidence,
perform the expensive LLM evaluation outside the database session,
and persist the resulting scores afterward.

This avoids holding a database connection open while waiting for
external LLM requests.

### 3. Database and evaluator implementation

#### 3.1 Evaluation score persistence

The EvalScore model stores:

- verdict_id
- faithfulness
- context_precision
- judge_model
- created_at

The Verdict relationship to EvalScore was used to associate each
evaluation with its generated verdict.

The evaluator supports:

- Loading the relevant claim and verdict.
- Retrieving available evidence snippets.
- Running both RAGAS metrics.
- Persisting the returned scores.
- Skipping evaluation when a score already exists.
- Returning null metric values when no usable evidence exists.

The no-evidence behavior is important: the system must not fabricate
an evaluation score when there is nothing to evaluate.

#### 3.2 RAGAS metric construction

Implemented in:

services/eval_worker/evaluator.py

The _build_metrics() function constructs the configured LLM judge
and the two RAGAS metrics.

The existing Groq client and model configuration are reused.

#### 3.3 Token-limit problem and correction

During the first live evaluation, the RAGAS request encountered
IncompleteOutputException.

Investigation showed that the configured LLM factory call did not
specify an adequate completion-token limit.

Correction:

The LLM factory configuration was updated to specify:

max_completion_tokens=4096

The evaluator was compiled successfully after the change, and
the evaluation worker image was rebuilt.

This addressed the missing explicit completion-token configuration.
It did not eliminate provider-side rate limits.

### 4. RabbitMQ evaluation worker

#### 4.1 Queue topology

Implemented evaluation-specific RabbitMQ topology in:

common/mq.py

Queues:

- verdict_evaluation
- verdict_evaluation_dlx
- verdict_evaluation_dlq
- verdict_evaluation_retry_10s
- verdict_evaluation_retry_30s
- verdict_evaluation_retry_60s

The evaluation queue is separate from document ingestion queues.

This prevents evaluation failures from interfering with PDF ingestion.

#### 4.2 Publishing evaluation jobs

Added:

- declare_evaluation_topology()
- publish_evaluation_job()
- publish_evaluation_retry_message()

The publisher sends the verdict identifier required by the
evaluation worker.

#### 4.3 Worker implementation

Implemented in:

services/eval_worker/worker.py

Worker responsibilities:

1. Consume evaluation messages.
2. Parse and validate the JSON payload.
3. Validate the verdict UUID.
4. Validate the retry counter.
5. Execute evaluate_verdict().
6. Acknowledge successful or already-completed jobs.
7. Retry transient failures.
8. Send malformed or exhausted jobs to the dead-letter queue.

The worker uses manual acknowledgements and prefetch=1.

This prevents messages from being acknowledged before processing
has completed.

Retry publication failure results in nack/requeue rather than
silently losing the evaluation request.

#### 4.4 Docker integration

Updated:

- services/gateway/Dockerfile
- docker-compose.yml

The evaluation worker code is included in the relevant Docker image
build context and the worker receives its required configuration,
including database, RabbitMQ, Qdrant, Redis and Groq settings.

The evaluation worker was rebuilt and started successfully.

### 5. Transactional outbox integration

The evaluation request must not be lost between verdict persistence
and RabbitMQ publication.

The existing generic transactional outbox was extended to support:

verdict.evaluation.requested

The dispatcher maps this event to publish_evaluation_job().

The outbox integration also supports the evaluation event payload
containing the verdict ID.

#### Problem discovered during live testing

An earlier fresh verification workflow generated a verdict but did
not create the expected generic evaluation outbox event.

Investigation identified the problem in:

services/kafka_worker/processor.py

The processor imported the OutboxEvent model but did not actually
create an evaluation OutboxEvent when processing the verdict.

Consequently, the Kafka workflow could complete without triggering
the RAGAS evaluation pipeline.

#### Correction

An OutboxEvent was added to the same database transaction as the
Kafka outbox and processed-event records.

Event details:

- event_type: verdict.evaluation.requested
- aggregate_type: verdict
- aggregate_id: verdict ID
- payload: verdict ID

This makes the evaluation request part of the same transaction
as the verdict-processing records.

The Kafka worker image was rebuilt and restarted.

A later fresh workflow confirmed that the generic outbox event
was created and published successfully.

### 6. Prometheus metrics endpoint

The gateway already had application lifecycle and dispatcher
functionality. Day 11 added HTTP-level Prometheus instrumentation.

Updated:

- requirements.txt
- services/gateway/main.py

Added dependency:

prometheus-client

Metrics:

1. rv_http_requests_total
   - Counter
   - Labels: method, route, status.

2. rv_http_request_duration_seconds
   - Histogram
   - Labels: method, route.

The gateway exposes:

GET /metrics

The endpoint uses generate_latest() to expose Prometheus metrics.

The gateway image was rebuilt and the endpoint was smoke-tested.

Important limitation:

The current endpoint exposes gateway HTTP request metrics.
It does not yet expose RAGAS score distributions, evaluation queue
depth, worker throughput or evaluation latency.

Those remain separate monitoring tasks.

### 7. First live RAGAS evaluation and debugging

A previously existing verdict was used for an initial evaluation.

The worker successfully reached Groq, but the first evaluation
encountered an incomplete-output error.

After the token configuration change, subsequent evaluation requests
also encountered HTTP 429 responses from Groq.

The OpenAI-compatible client performed automatic retries.

The worker's retry mechanism also remained available for transient
job failures.

A previously evaluated verdict was not suitable for validating
the new configuration because evaluator idempotency correctly
skipped an existing score.

Therefore, a fresh verdict was required for a clean validation.

#### First observed evaluation result

An earlier fresh evaluation produced:

- Faithfulness: 0.0
- Context Precision: approximately 0.6792
- Judge: openai/gpt-oss-20b

The evidence snippets were inspected.

All five retrieved web evidence records substantively supported
the claim:

"The Earth orbits the Sun."

The generated verdict also correctly explained the evidence.

The zero Faithfulness result therefore required investigation
rather than being accepted as proof that the verdict was unsupported.

### 8. Faithfulness root-cause investigation

RAGAS Faithfulness was inspected at implementation level.

The metric performs two major operations:

1. Generate atomic statements from the response.
2. Judge whether those statements can be inferred from the
   retrieved contexts.

The Faithfulness score is calculated from the proportion of
statements judged true.

A diagnostic run inspected the actual statements generated by
the model and the corresponding NLI verdicts.

Eight statements were generated from the explanation.

The explanation contained references such as:

- Evidence 1
- Evidence 2
- Evidence 3
- Evidence 4
- Evidence 5

However, the evaluator passed only concatenated evidence snippets.

The evidence titles and source identities were not preserved
in the contexts supplied to RAGAS.

The NLI judge therefore received an explanation referring to
numbered evidence items without receiving corresponding
numbered evidence contexts.

The diagnostic returned false verdicts for all eight statements.

The reasons showed that the judge could not reliably associate
the numbered evidence references with the unlabelled context.

This identified an input-alignment problem between the generated
explanation and the retrieved contexts.

It was not sufficient to conclude that the central claim was
unsupported.

### 9. Labelled evidence context correction

Investigation of the Evidence model and Kafka processor confirmed
that the required metadata was already stored:

- title
- source_url
- source_ref
- source_type
- snippet
- relevance_score

No database migration or new evidence schema was necessary.

The evaluator was changed to retrieve Evidence records rather
than only Evidence.snippet.

Evidence is ordered by:

1. Relevance score, descending, with null values last.
2. Evidence ID for deterministic ordering.

Each context is now formatted with:

- Evidence number.
- Evidence title.
- Source URL or source reference.
- Evidence snippet.

Example structure:

Evidence 1 | Title: ... | Source: ...
[Evidence snippet]

Evidence 2 | Title: ... | Source: ...
[Evidence snippet]

This preserves evidence identity and makes the context structure
consistent with references in the generated explanation.

#### Regression test

A new evaluator test was added:

test_evaluator_passes_labelled_evidence_contexts

The test verifies that:

- Evidence is passed to the scoring function.
- The context begins with an Evidence label.
- The evidence snippet is included.

The focused evaluator test suite passed:

4 passed.

The evaluator was compiled successfully and the evaluation worker
was rebuilt with the updated implementation.

### 10. Final live end-to-end validation

A completely fresh submission was created after the labelled-context
fix.

Submission:

37581c79-032d-4a6c-a835-ab02f7a54251

Input:

Day 11 RAGAS labelled-context validation

Claim:

The Earth orbits the Sun.

Claim ID:

f313d518-ec01-4138-b1f8-1118c3ac8c0d

The claim was approved through the gateway verification endpoint.

The following sequence was then confirmed:

1. Gateway accepted the submission.
2. Claim creation succeeded.
3. Claim approval succeeded.
4. Kafka processing completed.
5. Claim status became done.
6. A verdict was persisted.
7. The generic evaluation outbox event was created.
8. The outbox event reached published status.
9. RabbitMQ delivered the evaluation job.
10. The evaluation worker called the Groq judge.
11. RAGAS completed both metric evaluations.
12. EvalScore was persisted in PostgreSQL.

The database query confirmed:

- Claim status: done
- Event type: verdict.evaluation.requested
- Outbox status: published

Verdict ID:

980278bd-2a9b-4801-982c-aa746e2d28c2

#### Final persisted RAGAS result

Judge model:

openai/gpt-oss-20b

Faithfulness:

1.0

Context Precision:

0.99999999998

The score row was confirmed directly in PostgreSQL.

This demonstrated that the labelled-context correction resolved
the previously observed Faithfulness mismatch in this test case.

#### Rate-limit behavior during final validation

Groq returned a mixture of:

- HTTP 200 OK
- HTTP 429 Too Many Requests

The client automatically retried rate-limited requests.

The evaluation eventually completed and persisted both scores.

This confirms successful recovery in this run, but provider
rate limiting remains an operational constraint.

### 11. Automated validation and measured results

Focused evaluator tests:

- Evaluator tests: 4 passed.

Focused evaluation worker tests:

- Evaluation worker tests: 5 passed.

Outbox integration tests:

- Outbox tests: 4 passed after evaluation integration.

Earlier full test suite:

- 386 passed.
- 219 warnings.
- Execution time: 82.98 seconds.

Important qualification:

The 386-test full-suite result was recorded before the final
labelled-context evaluator change.

The focused evaluator suite passed after that change.
The complete suite still needs to be rerun against the final code.

Python compilation was successfully performed for the modified
evaluator, Kafka processor and gateway during implementation.

Docker builds for the gateway, Kafka worker and evaluation worker
completed successfully.

The live /metrics endpoint was also smoke-tested.

### 12. Project benefits

| Improvement | Engineering benefit |
|---|---|
| RAGAS Faithfulness | Measures support for generated response statements |
| Context Precision | Evaluates relevance of retrieved contexts |
| Asynchronous evaluation | Does not block verdict response on scoring |
| RabbitMQ evaluation worker | Separates evaluation workload from verification |
| Retry queues | Provides recovery for transient evaluation failures |
| Dead-letter queue | Isolates malformed and exhausted jobs |
| Evaluation idempotency | Prevents duplicate score persistence |
| Transactional outbox | Connects verdict persistence to evaluation requests |
| Labelled evidence contexts | Preserves evidence identity for the judge |
| Prometheus endpoint | Exposes gateway HTTP metrics |

### 13. Remaining limitations and issues

- Groq rate limits can increase evaluation completion time.
- The full test suite has not been rerun after the final evaluator change.
- Only a limited number of live evaluation cases have been measured.
- One successful Faithfulness score of 1.0 is not a general accuracy guarantee.
- Evaluation latency and throughput have not been benchmarked.
- Prometheus currently exposes gateway HTTP metrics, not complete
  evaluation or queue observability.
- Evaluation queue depth and worker health dashboards remain pending.
- Production monitoring and deployment validation remain pending.
- The project still requires broader golden-set evaluation.
- The evaluation worker's behavior under sustained provider failure
  requires further operational validation.

### 14. Day 11 completion checklist

#### Implementation

- [x] Inspect and reuse the existing RAGAS and Groq configuration.
- [x] Implement Faithfulness evaluation.
- [x] Implement Context Precision evaluation.
- [x] Persist EvalScore records.
- [x] Implement evaluation idempotency.
- [x] Handle verdicts with no usable evidence.
- [x] Create RabbitMQ evaluation topology.
- [x] Implement evaluation worker.
- [x] Implement retry and dead-letter handling.
- [x] Integrate evaluation requests with transactional outbox.
- [x] Fix missing evaluation event creation in Kafka processor.
- [x] Add labelled evidence contexts.
- [x] Add labelled-context regression test.
- [x] Add Prometheus HTTP metrics endpoint.
- [x] Integrate and rebuild Docker services.

#### Learning

- [ ] Intentionally skipped at the user's request.

#### Validation

- [x] Evaluator tests: 4 passed.
- [x] Evaluation worker tests: 5 passed.
- [x] Outbox tests: 4 passed.
- [x] Earlier full suite: 386 passed.
- [x] Python compilation checks.
- [x] Docker builds.
- [x] Gateway /metrics smoke test.
- [x] Live Kafka-to-verdict workflow.
- [x] Evaluation outbox publication.
- [x] RabbitMQ evaluation processing.
- [x] RAGAS score persistence.
- [x] Fresh labelled-context validation.
- [ ] Full test suite rerun after final evaluator change.
- [ ] Evaluation latency and throughput benchmark.
- [ ] Production monitoring and deployment audit.

### 15. Day 11 status

Implementation: Core implementation completed.

Learning: Intentionally skipped.

Validation: Focused tests and fresh live end-to-end validation passed.
Full regression suite after the final change remains pending.

Documentation and Git checkpoint: Pending.


## 17. Day 12 — MCP Server and Human-Approved Tool Workflows

### 17.1 Objective of the day

The objective of Day 12 was to integrate the Model Context Protocol (MCP) into Research Verifier and expose selected application capabilities as standardized tools.

The implementation was designed around two categories of tools:

1. Read operations — allow an MCP client to retrieve information and use existing verification capabilities.
2. Write operations — allow an MCP client to request changes, but require explicit human approval before any actual modification is executed.

The goal was not simply to create an MCP server. It was to establish a controlled tool-execution layer with input validation, approval tracking, execution status, and durable application events.

### 17.2 Expected impact on Research Verifier

Before this implementation, the project's verification capabilities were primarily accessed through its existing application services and APIs.

The MCP integration adds another standardized interface through which compatible AI clients can access those capabilities.

The changes provide:

- Standardized access to document search and claim verification.
- Access to web-search functionality through an MCP tool.
- A controlled mechanism for requesting document additions and deletions.
- A controlled mechanism for requesting verdict corrections.
- Human approval before executing write operations.
- Persistent records of approval and rejection decisions.
- Execution tracking and protection against repeated execution.
- Integration with the existing ingestion and event-processing architecture.

This makes the project more extensible while maintaining control over operations that modify application data.

### 17.3 Implementation — MCP server foundation

#### Step 1: MCP SDK installation and compatibility

- Inspected the existing Python environment and project dependencies.
- Configured the Python MCP SDK dependency.
- Changed the dependency constraint from `mcp==2.4.1` to `mcp<2`.
- Installed MCP SDK version `1.30.0`.
- Prepared the server to communicate through the MCP standard input/output transport.

The dependency adjustment was made to use the available compatible SDK version rather than keeping the earlier exact version constraint.

#### Step 2: MCP server and tool registration

Created the MCP server implementation under:

`services/mcp_server/server.py`

Registered six tools.

**Read tools:**

| Tool | Responsibility |
|---|---|
| `search_docs` | Search indexed project documents |
| `web_search` | Retrieve web evidence |
| `verify_claim` | Use the existing claim-verification capability |

**Write tools:**

| Tool | Responsibility |
|---|---|
| `add_document` | Request addition of a PDF document |
| `delete_document` | Request deletion of an existing document |
| `correct_verdict` | Request correction of a claim verdict |

The server exposes the existing project capabilities instead of creating an unrelated verification implementation.

### 17.4 Implementation — Input validation and pending actions

#### Step 3: Write-tool input validation

Created:

`services/mcp_server/write_tools.py`

Implemented validation for the three write tools.

For document addition:

- Validate the PDF filename.
- Validate the Base64-encoded content.
- Check the PDF file signature.
- Enforce the 25 MB document limit.

For document deletion:

- Validate the document UUID.

For verdict correction:

- Validate the claim UUID.
- Validate the requested verdict label.
- Require a non-empty explanation.

Invalid inputs are rejected before a pending action is created.

#### Step 4: Pending-action creation

Created:

`services/mcp_server/actions.py`

Write-tool requests do not directly modify project data.

Instead, they create a persistent pending-action record containing the requested operation and its payload.

The request records the requesting user and starts in a pending state.

The response communicates that human approval is required and that no application data has been changed yet.

This establishes the separation between requesting an operation and executing it.

### 17.5 Implementation — Human approval and rejection

#### Step 5: Database tracking for action execution

Extended the pending-action data model with execution-tracking fields:

- `execution_status`
- `executed_at`
- `execution_error`

Created migration:

`migrations/versions/8a179486ff74_track_pending_action_execution.py`

The migration was applied successfully using Alembic.

This allows the system to track both the human decision and the subsequent execution result.

#### Step 6: Approval and rejection workflow

Created:

`services/mcp_server/approval.py`

Implemented the `decide_action` workflow.

The workflow:

1. Validates the action UUID.
2. Validates the requested decision.
3. Retrieves and locks the pending action.
4. Records whether the action was approved or rejected.
5. Records the decision-maker and decision timestamp.
6. Prevents duplicate decisions.

Approval and rejection are recorded independently of execution.

An approved action still requires the execution stage; approval alone does not perform the requested operation.

### 17.6 Implementation — Approved-action execution

#### Step 7: Execution engine

Created:

`services/mcp_server/executor.py`

Implemented the approved-action execution mechanism.

The execution engine checks that an action has been approved before dispatching it to the corresponding handler.

It also records execution status and provides idempotent handling for repeated execution requests.

#### Step 8: Add-document execution

Implemented the document-addition handler.

The handler:

- Revalidates the supplied PDF data.
- Generates a deterministic document UUID.
- Writes the document through a temporary file.
- Uses an atomic file replacement operation.
- Creates the corresponding document database record.
- Creates an ingestion outbox event.

This connects MCP document addition to the existing asynchronous ingestion architecture.

#### Step 9: Delete-document execution

Implemented the document-deletion handler.

The handler:

- Locks and checks the target document.
- Protects documents with an active ingestion-worker lease.
- Handles pending ingestion events.
- Marks the document for deletion.
- Removes the corresponding Qdrant vectors.
- Validates the document file path against the configured upload directory.
- Removes the PDF file.
- Clears the associated submission reference.
- Deletes the document record.

The implementation also accounts for published ingestion events rather than treating every outbox event as cancellable.

Filesystem and vector-database operations still require further production-level concurrency and failure testing.

#### Step 10: Verdict-correction execution

Implemented the verdict-correction handler.

The handler:

- Validates the claim and requested verdict information.
- Locks the relevant claim.
- Creates a new verdict record rather than overwriting the original verification history.
- Creates a Kafka outbox event for `verdict.issued`.
- Creates a transactional outbox event for `verdict.evaluation.requested`.

This preserves the earlier verdict history while connecting the correction to the existing event and evaluation workflows.

### 17.7 Implementation — MCP protocol integration testing

Created:

`tests/test_mcp_protocol.py`

Added a real MCP standard input/output integration test using a separate server process.

The protocol validation includes:

- Tool discovery.
- Invalid-input handling.
- Successful read-tool invocation.
- Successful write-tool request creation.
- Verification that invalid requests return MCP errors.

The protocol test covers 24 individual checks:

- 20 invalid-input cases.
- 4 successful tool calls.

The successful write-tool calls verify that valid requests are accepted through the MCP protocol. Their approval and actual execution are tested separately.

The test subprocess was also configured to use the dedicated test PostgreSQL database through `TEST_POSTGRES_URL`, rather than relying on the Docker service hostname from the Windows host environment.

### 17.8 Implementation — Approval and execution test suites

Created:

- `tests/test_mcp_approval.py`
- `tests/test_mcp_execution.py`

The approval tests cover the human decision workflow, including valid decisions and duplicate-decision protection.

The execution tests cover approved-action execution and its operation-specific behavior, including:

- Add-document execution.
- Delete-document execution.
- Verdict correction.
- Refusal to execute actions without approval.
- Idempotent execution behavior.
- Execution-status tracking.

### 17.9 Problems and engineering work performed

The day involved more than creating the MCP tool definitions.

The following engineering issues and integration tasks were addressed:

1. **MCP SDK compatibility:** Adjusted the dependency constraint and installed a compatible SDK version.
2. **Separation of approval and execution:** Ensured that approving a request does not automatically execute it.
3. **Persistent execution tracking:** Extended the pending-action model and introduced a database migration.
4. **Safe document ingestion:** Connected approved document additions to the existing transactional outbox and ingestion worker.
5. **Deletion protection:** Added active-worker lease checks and filesystem path validation.
6. **Verification-history preservation:** Implemented verdict correction by creating a new verdict instead of overwriting the previous record.
7. **Event integration:** Connected verdict correction to the Kafka and evaluation outbox mechanisms.
8. **MCP subprocess database configuration:** Corrected the test subprocess environment so it uses the dedicated test database.
9. **Protocol-level testing:** Added a real stdio MCP integration test rather than relying exclusively on direct Python function tests.

These steps connected the MCP implementation to the existing database, document ingestion, event-processing, and evaluation architecture.

### 17.10 Validation and measured results

#### MCP protocol validation

Command:

`pytest .\tests\test_mcp_protocol.py -v -s`

Actual result:

- Protocol integration test: 1 passed.
- Invalid-input checks: 20/20 passed.
- Successful protocol calls: 4/4 passed.
- Total protocol checks: 24/24 passed.
- Execution time: 29.02 seconds.

#### Approval and execution validation

Command:

`pytest .\tests\test_mcp_approval.py .\tests\test_mcp_execution.py -v`

Actual result:

- Approval tests: 5 passed.
- Execution tests: 9 passed.
- Combined: 14 passed.
- Execution time: 3.26 seconds.

#### Validation summary

| Validation | Actual result |
|---|---:|
| MCP tool protocol checks | 24/24 |
| Invalid-input protocol checks | 20/20 |
| Successful protocol calls | 4/4 |
| Approval tests | 5 passed |
| Execution tests | 9 passed |
| Combined approval and execution tests | 14 passed |
| MCP protocol pytest test | 1 passed |

The protocol test and the 14 approval/execution tests represent 15 pytest tests in total, alongside the 24 individual protocol checks. They should not be reported as 39 pytest tests.

### 17.11 What this implementation adds to the project

| Area | Change introduced |
|---|---|
| AI interoperability | MCP server exposes six application tools |
| Document search | MCP clients can search indexed documents |
| Verification | MCP clients can invoke claim verification |
| Web research | Web-search capability is exposed as a tool |
| Controlled writes | Write requests create pending actions |
| Human oversight | Approval and rejection are recorded |
| Execution safety | Unapproved actions cannot be executed |
| Document ingestion | Approved additions create durable ingestion events |
| Document deletion | Active ingestion leases are checked |
| Verdict history | Corrections create new verdict records |
| Event architecture | Verdict corrections publish through outbox mechanisms |
| Reliability | Execution status and idempotency are implemented |

### 17.12 Remaining work and limitations

The following tasks are not yet considered complete:

- [ ] Verify pending-action records created through the protocol integration test.
- [ ] Review MCP tool permissions and security boundaries.
- [ ] Perform a deeper filesystem and concurrency audit.
- [ ] Validate failure recovery during document deletion.
- [ ] Run the complete project regression suite after the MCP changes.
- [ ] Review all modified files and separate Day 9 changes from Day 12 changes.
- [ ] Create the appropriate Git checkpoint.
- [ ] Update the project results and handoff documentation.

The successful focused tests do not establish full production readiness. Broader regression, security, concurrency, and operational validation remain necessary.

### 17.13 Day 12 completion checklist

#### Implementation

- [x] MCP SDK configured.
- [x] MCP server created.
- [x] Three read tools registered.
- [x] Three write tools registered.
- [x] Write-tool input validation implemented.
- [x] Pending-action creation implemented.
- [x] Approval and rejection workflow implemented.
- [x] Decision metadata persisted.
- [x] Duplicate decisions prevented.
- [x] Approved-action execution implemented.
- [x] Add-document execution integrated with ingestion outbox.
- [x] Delete-document execution implemented with lease protection.
- [x] Verdict correction implemented without overwriting history.
- [x] Execution tracking and idempotency implemented.
- [x] MCP protocol integration tests created.

#### Learning

- [ ] Detailed MCP conceptual learning remains pending.

#### Validation

- [x] MCP protocol validation: 24/24 checks passed.
- [x] Invalid-input validation: 20/20 passed.
- [x] Successful protocol calls: 4/4 passed.
- [x] Approval tests: 5 passed.
- [x] Execution tests: 9 passed.
- [x] Combined approval and execution tests: 14 passed.
- [ ] Full project regression suite after MCP changes.
- [ ] Security and concurrency audit.
- [ ] Production-level failure testing.

#### Documentation and Git

- [ ] Detailed Day 12 progress recorded.
- [ ] Day 12 measured results recorded in `docs/results.md`.
- [ ] Day 12 changes reviewed and committed.
- [ ] Handoff updated with the next exact task.

### 18. Day 12 status

**Implementation:** Core MCP server, tool registration, human approval, and approved-action execution implemented.

**Learning:** Detailed MCP conceptual learning intentionally remains pending.

**Validation:** MCP protocol, approval, and execution focused tests passed.

**Documentation:** Detailed daily progress entry being recorded.

**Git checkpoint:** Pending.

**Overall:** Core Day 12 implementation completed; broader regression and production-readiness validation remain outstanding.

### 19. Next milestone — Day 13: Screenshot Input and Vision Integration

The next milestone is to extend the existing claim-verification workflow to accept screenshot/image claims.

The objective is to let users submit screenshots as evidence or claim input and connect image understanding to the existing verification pipeline.

The implementation must reuse the existing architecture and preserve the original MVP scope.

Do not repeat completed MCP work or introduce unapproved scope changes.
## Project Completion Levels � 2026-12-31

### Level 1 � Implementation: COMPLETE
- Evidence preparation integrated into the verification flow.
- Kafka transactional outbox and worker processing integrated.
- Frontend API client and backend endpoint definitions reviewed.
- Frontend TypeScript typecheck passed.
- Frontend production build passed.
- Vision/screenshot input remains deliberately deferred.

### Level 2 � Technical Validation: PENDING
- End-to-end workflow and runtime integration.
- Evidence correctness, persistence, and evaluation.
- Distributed failure recovery and Kafka/outbox validation.
- RAGAS, retrieval, latency, load, MCP, security, and monitoring checks.

### Level 3 � Final Delivery: PENDING
- Git review, CI, fresh deployment, public demo, documentation, and delivery materials.

## Session update � 2026-12-31 (02:00 IST)

### Current verified position
- Full regression: 434 passed, 0 failed (82.61 seconds).
- Locust smoke: 146 requests, 0 failures; aggregate p95 19 ms.
- Live claim-verification-to-RAGAS persistence: demonstrated.
- Latest documented live sample: faithfulness 0.3333, context precision 0.7679.
- E2E evidence recorded in `docs/results.md` Section 12.
- Fresh E2E confirmation is the immediate validation task.

### Remaining validation and delivery
- Fresh live E2E run and persisted EvalScore confirmation.
- Investigate retrieval relevance and low faithfulness.
- Complete remaining original handoff evidence: 40-claim golden set, retrieval ablation, cache comparison, broader Locust load, chaos write-up, user feedback, public demo, GitHub and engineering write-up.
- Review uncommitted changes before staging or committing.
- Production deployment and operational readiness remain unproven.

### Next exact action
Run a fresh API workflow: create submission, add claim, verify it, retrieve the completed verdict, then confirm its EvalScore row in PostgreSQL. Record actual IDs and measurements only.


## 2026-12-31 — Consolidated validation report
- Created and verified: docs/validation_report.md (12 sections).
- Documents golden-set, regression, Redis, RabbitMQ, Kafka, RAGAS, MCP and Locust measurements, evidence paths, limitations and remaining work.
- Latest recorded full regression: 434 passed, 0 failed (82.61s).
- Latest Locust smoke: 146 requests, 0 failures; five users for 30 seconds.
- Golden set: 40/40 correct; expected-page retrieval 39/40. G031 was correctly classified despite missing its expected page.
- Next: review the report and synchronize remaining delivery tasks; do not repeat successful tests without a code change or evidence gap.


## 2026-12-31 � Current progress

- [x] Implement document evidence relevance filtering.
- [x] Add retrieval-node regression test.
- [x] Confirm irrelevant chunks are excluded in the actual corpus check.
- [x] Reuse existing graph fallback tests.
- [x] Focused retrieval and graph tests: 10/10 passed.
- [ ] Calibrate the reranker relevance threshold against a representative evaluation set.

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

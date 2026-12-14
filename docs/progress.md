# Research Verifier — Progress Tracking

**Updated**: 2026-12-14
**Active Plan**: Master Playbook v3.0 (docs/playbook.md)
**Authoritative Design**: docs/design.md
**Decisions Log**: docs/decisions.md
**Learning Notes**: docs/progress.md (LEARNINGS.md is historical)

---

## Sprint Overview

**Timeline**: Day 1 (2026-12-09) → Day 15 (2026-12-23)
**Current Day**: Day 1 completion (documentation and validation)
**Goal**: AI-powered multi-source claim verification platform

---

## Day-by-Day Progress

### Day 1 — Foundation (2026-12-09 to 2026-12-14)

| Task | Status | Verified | Notes |
|------|--------|----------|-------|
| Development environment setup | ✅ Done | Yes | Windows 11, WSL2, Docker Desktop |
| Git repository | ✅ Done | Yes | GitHub repo created, cloned |
| Groq connectivity | ✅ Done | Yes | API tested, openai/gpt-oss-20b |
| Tavily connectivity | ✅ Done | Yes | API tested via scripts/test_tavily.py |
| OpenAlex initial connectivity | ✅ Done | Yes | API tested via scripts/test_openalex.py |
| PostgreSQL independent test | ✅ Done | Yes | Container health check passed |
| Redis independent test | ✅ Done | Yes | Container health check passed |
| RabbitMQ independent test | ✅ Done | Yes | Container health check passed |
| Qdrant independent test | ✅ Done | Yes | Container health check passed |
| FastAPI dependency health test | ✅ Done | Yes | Import test passed |
| Original architecture drafted | ✅ Done | Yes | docs/design.md created |
| Competitor intelligence archived | ✅ Done | Yes | Moved to docs/archive/ |
| Original golden dataset restored | ✅ Done | Yes | golden_set.csv with 10 claims |
| n8n Compose configuration present | ✅ Done | Yes | In docker-compose.yml |
| Finalize active documentation | 🔄 In Progress | — | CLAUDE.md, AGENTS.md, GEMINI.md, design.md, decisions.md updated |
| Record progress and learning backlogs | 🔄 In Progress | — | Progress tracker created; LEARNINGS.md retained as historical |
| Validate golden dataset | ⏳ Pending | No | pdfplumber unavailable; source validation deferred to Day 4 |
| Final Day 1 commit | ⏳ Pending | — | After documentation complete |

**Day 1 Completion**: 13/17 tasks verified complete. 4 tasks pending (all documentation/validation).

---

### Day 2 — n8n and Groq (Planned)

| Task | Status | Notes |
|------|--------|-------|
| Start and validate n8n | ⏳ Planned | n8n in docker-compose.yml, runtime validation needed |
| Configure Groq credentials securely | ⏳ Planned | .env configured, test in n8n |
| Build claim extraction workflow | ⏳ Planned | n8n workflow calling Groq API |
| Define structured JSON output | ⏳ Planned | Claim extraction schema |
| Test three sample inputs | ⏳ Planned | From golden_set.csv |
| Test invalid input and malformed output | ⏳ Planned | Error handling |
| Export workflow without secrets | ⏳ Planned | n8n workflow export |

---

### Day 3 — FastAPI and PostgreSQL (Planned)

| Task | Status | Notes |
|------|--------|-------|
| Database models and schemas | ⏳ Planned | SQLAlchemy models per design.md |
| Persistent submissions and claims | ⏳ Planned | CRUD operations |
| Claim review and approval endpoints | ⏳ Planned | PATCH /claims/{id}, POST /submissions/{id}/verify |
| Results and job status endpoints | ⏳ Planned | GET /claims/{id}, GET /submissions/{id} |
| Gateway Dockerfile | ⏳ Planned | Multi-stage build |
| API and database tests | ⏳ Planned | pytest with test database |

---

### Days 4-15 — Remaining Sprint (Planned)

Per Master Playbook v3.0 checklist:
- **Day 4**: Evidence Collection (PDF extraction, Tavily, OpenAlex, golden set → 20)
- **Day 5**: Qdrant and RAG (chunking, embeddings, indexing, retrieval, golden set → 30)
- **Day 6**: LangGraph Agent (workflow, tools, verdicts, contradictions, baseline eval, golden set → 40)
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
| Golden dataset size | 10 claims | 2026-12-09 | Structurally validated |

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
| docs/design.md | Technical architecture | ✅ Current |
| docs/decisions.md | Architecture decision log | ✅ Current (17 decisions) |
| docs/playbook.md | Master Playbook v3.0 | ✅ Current (local changes) |
| docs/progress.md | This file | ✅ Created |
| docs/handoff.md | Original project reference | ✅ Archived |
| LEARNINGS.md | Historical learning notes | ✅ Current (Day 1) |
| golden_set.csv | 10 test claims | ✅ Structurally valid |
| docker-compose.yml | Infrastructure | ✅ Core + n8n |
| .env.example | Config template | ✅ Current |
| CLAUDE.md / AGENTS.md / GEMINI.md | Agent instructions | ✅ Updated |

---

## Next Actions (Priority Order)

1. **Complete Day 1 documentation** — Finalize all .md files, commit playbook.md changes
2. **Validate golden dataset** — Install pdfplumber on Day 4, verify 10 claims against PDFs
3. **Day 2 kickoff** — Start n8n runtime validation, build Groq extraction workflow
4. **Provider quota check** — Verify Groq, Tavily, OpenAlex free-tier limits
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

### Next Milestone
Day 3 - FastAPI backend, PostgreSQL persistence,
claim review and approval endpoints, Dockerfile and tests.

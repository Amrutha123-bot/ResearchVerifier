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
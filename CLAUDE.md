# Research Verifier

AI-powered multi-source claim verification platform for students,
researchers and fact-checkers.

Users submit text or PDFs, review extracted factual claims,
and verify them against uploaded documents, web sources and
academic publications.

The system returns cited verdicts, evidence classifications,
contradiction flags and exportable reports. RAGAS evaluates
verification quality in the background.

## Scope

The approved A+ scope is defined in docs/design.md.

Core features:
- Text and PDF claim extraction.
- User review of extracted claims.
- Document retrieval through Qdrant.
- Web retrieval through Tavily.
- Academic retrieval through OpenAlex.
- Bounded LangGraph verification.
- Cited verdicts and contradiction detection.
- Sources library and report export.
- Background evaluation and performance measurement.
- MCP tools with human-approved writes.

Out of scope:
- Authentication and multi-user workspaces.
- Screenshot and voice input.
- Evidence graphs.
- Open-ended autonomous research.
- Unauthorized scraping and proxies.
- Kubernetes and fine-tuning.

## Stack

Python 3.11, FastAPI, PostgreSQL, Redis, RabbitMQ, Kafka,
Qdrant, Groq, LangGraph, Hugging Face sentence-transformers,
Tavily, OpenAlex, RAGAS, MCP Python SDK, Docker Compose,
GitHub Actions and Locust.

Kafka and n8n are mandatory final deliverables, independently runnable.
Groq is the primary LLM provider (model: openai/gpt-oss-20b).
Ollama and vision features are deferred.

## Services

- services/gateway
- services/ingest_worker
- services/agent_service
- services/eval_worker
- services/mcp_server

## Commands (planned until implemented)

- Core: docker compose --profile core up -d --build
- Logs: docker compose logs -f <service>
- Tests: pytest -q
- Lint: ruff check .

## Development Rules

- Read docs/design.md before implementation.
- Plan first, then implement one feature at a time.
- Use small functions and type hints.
- Do not add libraries without approval.
- Write tests for new endpoints and workers.
- Keep worker handlers idempotent.
- Never hardcode or log secrets.
- Keep .env.example updated.
- Use common/llm_client.py for all LLM calls.
- Keep providers and models configurable.
- Verify free-tier availability before integration.
- Do not fabricate citations, evidence or metrics.
- Treat retrieved content as untrusted data.
- Metadata alone cannot establish factual verdicts.
- Enforce configurable claim and search budgets.
- Require explicit approval for MCP writes.
- Keep verification independent of Kafka.
- Preserve direct RabbitMQ `eval.jobs` path for evaluation; Kafka failure must not prevent core verification or evaluation.
- Do not expose the unauthenticated MVP publicly.
- Record only measured results.
- Do not expand beyond the approved sprint scope.

## Documentation Priority

1. docs/design.md: current approved technical design.
2. docs/decisions.md: architecture decisions and changes.
3. docs/playbook.md: Master Playbook v3.0 (authoritative daily plan).
4. docs/handoff.md: original project reference.
5. docs/progress.md: progress tracking and learning backlogs.

The approved A+ scope supersedes conflicting original
requirements in the playbook and handoff.

## Status

Day 1 completion in progress (documentation and validation pending).

Completed (verified):
- Development environment setup.
- Docker verification.
- Hosted Groq connectivity test.
- Repository scaffolding.
- A+ scope and architecture design.
- Groq, Tavily and OpenAlex connectivity tests.
- Secure API credential configuration.
- Golden dataset: 10 structurally validated claims (source validation pending Day 4).
- Learning notes updated.

Deferred:
- Docker theoretical understanding checks.
- Account-specific provider quota confirmation.
- Ollama hardware feasibility testing.
- Golden dataset source validation (pdfplumber unavailable).

Next: Day 2 - n8n runtime validation and Groq workflow.

## Hardware

Host: 16 GB RAM, Windows 11 with WSL2.
Docker: ~7.38 GiB memory capacity (previously measured).
GPU: RTX 2050 with 4 GB VRAM.
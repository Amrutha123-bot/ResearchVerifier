# Research Verifier — Agent Instructions

This file provides context for AI agents working on this repository.
Authoritative references: **docs/design.md**, **docs/decisions.md**, **docs/playbook.md**, **docs/progress.md**.

## Project Summary

AI-powered multi-source claim verification platform. Users submit text/PDF, extract claims, verify against documents (Qdrant), web (Tavily), and academic (OpenAlex) sources. Returns cited verdicts with contradiction flags. RAGAS evaluates quality in background. MCP server exposes tools with human-approved writes.

## Stack

Python 3.11, FastAPI, PostgreSQL, Redis, RabbitMQ, Kafka, Qdrant, Groq (openai/gpt-oss-20b), LangGraph, Hugging Face sentence-transformers, Tavily, OpenAlex, RAGAS, MCP Python SDK, Docker Compose, GitHub Actions, Locust.

Kafka and n8n: mandatory final deliverables, independently runnable.
Groq: primary LLM provider.
Ollama and vision: deferred.

## Services

- `services/gateway` — FastAPI API, claim review, job queueing, rate limiting
- `services/ingest_worker` — PDF ingestion, chunking, embedding, Qdrant indexing
- `services/agent_service` — LangGraph verification workflow, claim extraction
- `services/eval_worker` — RAGAS evaluation (consumes RabbitMQ `eval.jobs` directly)
- `services/mcp_server` — MCP tools (read: search, verify; write: pending approval)

## Key Architecture Rules

- All LLM calls via `common/llm_client.py` (configurable provider/model)
- Worker handlers idempotent (keyed by job ID)
- RabbitMQ carries commands (ingest, extract, verify, eval jobs)
- Kafka carries domain events (claim.submitted, verdict.issued, feedback.given)
- Evaluation path: RabbitMQ `eval.jobs` direct; Kafka independent; no duplicate eval jobs
- Verification works without Kafka
- Cache keys include claim, sources, document version, model, prompt, budgets
- Metadata alone never establishes verdict

## Development Workflow

- Read docs/design.md first
- Plan before coding, one feature at a time
- Small functions, type hints, no new libs without approval
- Tests for every endpoint/worker
- Never hardcode secrets; use .env (tracked in .env.example)
- Record only measured results

## Hardware Constraints

Host: 16 GB RAM, Windows 11/WSL2. Docker: ~7.38 GiB capacity. GPU: RTX 2050 4GB VRAM.

## References

- Technical design: `docs/design.md`
- Decisions log: `docs/decisions.md`
- Daily plan: `docs/playbook.md` (Master Playbook v3.0)
- Progress & learning: `docs/progress.md`, `LEARNINGS.md`
- Golden dataset: `golden_set.csv` (10 claims, source validation pending Day 4)
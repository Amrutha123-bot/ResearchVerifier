# Research Verifier

An AI-powered multi-source claim verification platform for students, researchers and fact-checkers.

## Project Status

Core implementation and focused validation are complete. The platform supports asynchronous claim verification, evidence-backed verdicts and automated quality evaluation.

## 🔗 Live Demo

- **Application:** https://researchverifier.researchverifier.workers.dev/
- **Backend API Documentation:** https://researchverifier.onrender.com/docs

## Implemented Features

- Document ingestion and semantic retrieval.
- Multi-source verification using documents, web and academic sources.
- Evidence-backed verdicts with traceable citations.
- LangGraph-based verification workflows.
- Redis caching and rate limiting.
- RabbitMQ background jobs, retries and dead-letter queues.
- Kafka event processing with transactional outbox and idempotency.
- Background RAGAS quality evaluation.
- MCP tools with human-approved write operations.
- Automated testing and load testing.

## Architecture

```mermaid
flowchart LR
    UI[Web UI] --> GW[FastAPI Gateway]
    MCP[MCP Server] --> GW
    GW --> PG[(PostgreSQL)]
    GW --> RD[(Redis)]
    GW --> RMQ[RabbitMQ]
    GW --> OB[Transactional Outbox]
    OB --> KF[Kafka]
    KF --> KW[Kafka Worker]
    KW --> AS[Agent Service]
    RMQ --> IW[Ingest Worker]
    RMQ --> EW[Evaluation Worker]
    IW --> QD[(Qdrant)]
    AS --> QD
    AS --> PG
    AS --> GQ[Groq]
    AS --> TV[Tavily]
    AS --> OA[OpenAlex]
    EW --> PG
    EW --> GQ
```

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python 3.11, FastAPI |
| Agent orchestration | LangGraph |
| LLM | Groq |
| Vector database | Qdrant |
| Embeddings | Hugging Face BGE-small |
| Web search | Tavily |
| Academic search | OpenAlex |
| Database | PostgreSQL |
| Caching | Redis |
| Background jobs | RabbitMQ |
| Event streaming | Kafka |
| Evaluation | RAGAS |
| Tool integration | MCP |
| Infrastructure | Docker Compose |
| Load testing | Locust |
| Automation | n8n |

## Verified Results

| Metric | Result |
|---|---:|
| Golden-set accuracy | 40/40 |
| Expected-page retrieval | 39/40 |
| Regression tests | 434 passed |
| MCP protocol checks | 24/24 passed |
| Locust smoke test | 146 requests, 0 failures |
| Locust aggregate p95 | 19 ms |
| Redis cache median latency reduction | 68.78% |
| Worker crash recovery | Passed |

Results are workload-specific. The Redis benchmark used a mocked LLM, the Locust smoke test used five users, and crash recovery used stubbed indexing. The regression result predates the latest retrieval-filter change.

See [Validation Report](docs/validation_report.md) and [Detailed Results](docs/results.md) for methodology and limitations.

## Engineering Decisions

- RabbitMQ handles asynchronous jobs and retries.
- Kafka provides replayable domain events.
- The transactional outbox reduces lost-event risk.
- Idempotency protects persisted results against duplicate delivery.
- Redis supports caching and request rate limiting.
- RAGAS evaluates answer grounding and retrieval quality.

## Quickstart

Requirements: Docker Desktop, Docker Compose, API credentials and local embedding and reranker models.

Configure the required API keys and local model directories before starting.

```bash
docker compose up -d --build
```

API documentation: http://localhost:8000/docs

## Known Limitations

- LLM-generated verdicts can be incorrect.
- Retrieval quality requires further calibration.
- RAGAS scores vary across individual evaluations.
- Kafka delivery is at-least-once, not exactly-once.
- Production-scale load and operational reliability remain unverified.
- Authentication and multi-user isolation are outside the current MVP scope.
- The unauthenticated MVP is intended for controlled demonstrations.

## Documentation

- [Technical Design](docs/design.md)
- [Architecture Decisions](docs/decisions.md)
- [Validation Report](docs/validation_report.md)
- [Evaluation Results](docs/results.md)
- [Learning Notes](LEARNINGS.md)
- [Original Playbook](docs/playbook.md)
- [Original Handoff](docs/handoff.md)

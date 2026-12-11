# Research Verifier

An AI-powered multi-source claim verification platform
for students, researchers and fact-checkers.

## Project Status

Under development as a 15-day engineering sprint.
The architecture is designed, but the application
is not yet implemented.

## Planned Features

- Automatic factual claim extraction from text and PDFs.
- User review and editing of extracted claims.
- Verification using documents, web and academic sources.
- Evidence-backed verdicts with traceable citations.
- Supporting, refuting and neutral evidence classification.
- Contradiction detection.
- Reference document management.
- Exportable verification reports.
- Background RAGAS quality evaluation.
- Measured accuracy, latency and reliability.
- MCP tools with human-approved write operations.

## Workflow

1. Submit text or PDF.
2. Extract factual claims.
3. Review and approve claims.
4. Select evidence sources.
5. Retrieve and classify evidence.
6. Generate cited verdicts.
7. Identify contradictions.
8. Export reports and inspect quality metrics.

## Architecture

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

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python 3.11, FastAPI |
| Agent orchestration | LangGraph |
| LLM | Groq, configurable provider |
| Document search | Qdrant |
| Embeddings | Hugging Face |
| Web search | Tavily |
| Academic search | OpenAlex |
| Database | PostgreSQL |
| Cache | Redis |
| Background jobs | RabbitMQ |
| Event streaming | Kafka |
| Evaluation | RAGAS |
| Tool integration | MCP Python SDK |
| Infrastructure | Docker Compose |
| CI | GitHub Actions |
| Load testing | Locust |
| Optional automation | n8n |

## Engineering Decisions

RabbitMQ handles asynchronous commands and retries.

Kafka provides an optional replayable event log.

Core verification and evaluation work independently
of Kafka.

Hosted LLMs and CPU-based embeddings reduce local
hardware requirements.

## Quickstart (Planned)

These commands will become available after the
corresponding services are implemented.

```bash
docker compose --profile core up -d --build
```

Optional evaluation:

```bash
docker compose --profile core --profile evaluation up -d
```

Optional events:

```bash
docker compose --profile core --profile events up -d
```

## Evaluation

Planned measurements:

- Verdict accuracy against manually verified claims.
- Claim extraction quality.
- RAGAS faithfulness and context precision.
- Retrieval ablation experiments.
- Cached and uncached latency.
- Concurrent request performance.
- Worker crash recovery.
- MCP tool test pass rate.

No benchmark results are claimed yet.

## Known Limitations

- LLM-generated verdicts can be incorrect.
- Academic abstracts may omit important context.
- Metadata and citation counts do not establish truth.
- External API quotas require verification.
- The full stack may exceed available 8 GB RAM.
- Authentication and multi-user isolation are out of scope.
- The unauthenticated MVP is intended for controlled demos.

## Documentation

- [Technical Design](docs/design.md)
- [Architecture Decisions](docs/decisions.md)
- [Original Playbook](docs/playbook.md)
- [Original Handoff](docs/handoff.md)
- [Evaluation Results](docs/results.md)
- [Learning Notes](LEARNINGS.md)

The current technical design supersedes conflicting
requirements in the original playbook and handoff.

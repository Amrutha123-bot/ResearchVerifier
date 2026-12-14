# Architecture Decisions

## 1. LLM Provider: Groq over Ollama
**Date**: 2026-12-09
**Context**: Laptop has 4 GB GPU; Ollama deferred due to hardware constraints. Groq free tier tested successfully with openai/gpt-oss-20b.
**Decision**: Use Groq as default LLM provider via llm_client.py abstraction. No local model runner in Compose. Optional local LLM configuration preserved for future use.
**Consequence**: Lower local RAM usage; requires internet; rate limits apply.

## 2. Docker Compose Profiles for Resource Management
**Date**: 2026-12-09
**Context**: 8 GB RAM may not run full stack (Kafka + RabbitMQ + Redis + Qdrant + Postgres + 4 services + n8n) simultaneously. This is a potential constraint, not a measured failure.
**Decision**: Define profiles: core (gateway, postgres, redis, qdrant, rabbitmq, ingest_worker, agent_service), events (kafka), evaluation (eval_worker), automation (n8n), mcp (mcp_server), full (all). Document in design.md. Implement on Day 2+.
**Consequence**: Developers choose profile per task; CI uses `core` + `events`. RabbitMQ is in `core` because asynchronous workers require it. Kafka, n8n, eval_worker, mcp_server are independently selectable.

## 3. Vision Input: Deferred to Day 13
**Date**: 2026-12-09
**Context**: Playbook Day 13 covers vision. No local vision model fits 4 GB GPU reliably.
**Decision**: Record as pending. Options: OCR (Tesseract/PaddleOCR) + text LLM, or hosted vision API (Gemini Vision, GPT-4o-mini). No specific model availability or free-tier limits assumed.

## 4. Reranker Selection: Deferred to Day 6
**Date**: 2026-12-09
**Decision**: Compare bge-reranker-base vs large vs none on golden set. Config flag: USE_RERANK.

## 5. RAGAS Judge: Deferred to Day 11
**Date**: 2026-12-09
**Decision**: Use hosted judge (Groq llama3-8b or Gemini Flash) or Colab batch. Config: JUDGE_PROVIDER, JUDGE_MODEL. No specific model assumed available or free.

## 6. Kafka vs RabbitMQ Split
**Date**: 2026-12-09
**Decision**: Keep both per playbook (learning goal). RabbitMQ for commands (ingest.jobs, claim.verify, eval.jobs). Kafka for domain events (claim.submitted, verdict.issued, feedback.given). The eval worker consumes evaluation jobs from RabbitMQ `eval.jobs` directly; Kafka `verdict.issued` is an independent optional event. Evaluation works without Kafka.

## 7. LLM Abstraction Layer
**Date**: 2026-12-09
**Decision**: All LLM access goes through `common/llm_client.py` with a unified interface. Provider and model configurable via LLM_PROVIDER, GROQ_MODEL, GEMINI_MODEL, OPENROUTER_MODEL. No hardcoded model names in application code.
**Consequence**: Easy to swap providers; test with mock client; fallback chains possible.

## 8. 8 GB RAM Constraint
**Date**: 2026-12-09
**Context**: Full stack may exceed 8 GB RAM. Not yet measured.
**Decision**: Document as potential resource constraint. Use Docker Compose profiles to mitigate. Profile selection is a proposed design only — not yet implemented.
## 9. Approved A+ Project Scope

**Context**: The original single-claim verifier was expanded
to support structured multi-source research verification.

**Decision**:
- Extract factual claims from pasted text and PDFs.
- Allow user review before verification.
- Add OpenAlex as the academic evidence provider.
- Classify evidence as supports, refutes or neutral.
- Distinguish full text, abstracts and metadata-only records.
- Add contradiction detection and cited report export.
- Retain RabbitMQ, Redis, Kafka, RAGAS and MCP.
- Keep n8n optional.
- Exclude screenshots, authentication, evidence graphs and
  open-ended autonomous research.

**Consequence**: The existing five-service architecture
is retained. The agent service also handles claim extraction
and academic retrieval.

This decision supersedes Decision 3 (vision input).

## 10. Claim Extraction Queue

**Decision**: Add claim.extract to the RabbitMQ job queues.

Extraction and verification remain separate operations,
allowing users to review claims before verification.

No additional microservice is required.

## 11. Bounded Verification

**Decision**: Begin with configurable limits of five claims
per submission, two searches per source per claim and ten
evidence items passed to the LLM.

These are proposed development defaults, not measured
optimal settings or provider quotas.

## 12. Evidence and Cache Integrity

**Decision**:
- Metadata alone cannot determine a factual verdict.
- Contradiction flags are independent of verdict labels.
- Cache keys include source selection, document version,
  model settings, prompt version and search budgets.
- Retrieved content is treated as untrusted evidence.

## 13. Implementation Workflow

**Decision**: Continue with manual, guided implementation.

The agent instruction files are retained as project context.
No external coding agent is required.

The original playbook and handoff remain historical
references. Current design.md governs implementation.

## 14. Final Sprint Scope - 2026-12-11

This decision supersedes conflicting earlier scope decisions.

- Use both LangChain and LangGraph.
- Retain Tavily, OpenAlex, Redis, RabbitMQ and Qdrant.
- Kafka and n8n are required sprint deliverables,
  but independently runnable to manage memory.
- Groq remains the primary LLM provider.
- Ollama is conditional on hardware testing.
- Four main UI pages: Verify, History, Sources, EVALS.
- Support adding, editing, deleting and selecting draft claims.
- Include basic history, citations and report export.
- Include RAGAS, model comparison and retrieval experiments.
- Retain MCP with human-approved writes.
- Advanced history, stars and reverification are secondary.
- Authentication is deferred.
- Visual styling will be finalized during frontend development.
- Target working demo: December 20.
- Final deadline: December 23.
- No fabricated metrics or unauthorized proxy rotation.

## 15. Hardware Specification Update - 2026-12-14

**Context**: Actual host hardware is 16 GB RAM (not 8 GB), Docker measured capacity ~7.38 GiB, GPU RTX 2050 4GB VRAM.
**Decision**: Update all documentation to reflect actual hardware. The 8 GB constraint in Decision 8 is superseded.
**Consequence**: More headroom for concurrent services; profiles still recommended for resource management.

## 16. n8n and Kafka: Mandatory Final Deliverables - 2026-12-14

**Context**: Master Playbook v3.0 and Decision 14 require Kafka and n8n as required sprint deliverables. Decision 9 stated "Keep n8n optional" — superseded.
**Decision**: Both n8n and Kafka are mandatory final deliverables, independently runnable to manage Docker memory. n8n handles claim extraction automation (Day 2). Kafka handles async domain events, consumer groups, replay (Day 10). Evaluation path remains RabbitMQ `eval.jobs` direct; Kafka independent; no duplicate eval jobs.
**Consequence**: design.md updated; docker-compose.yml adds Kafka on Day 10; profiles implemented when services require them.

## 17. Groq Model Specification - 2026-12-14

**Context**: .env.example specifies GROQ_MODEL=openai/gpt-oss-20b.
**Decision**: Record Groq model as openai/gpt-oss-20b in all documentation.
**Consequence**: Consistent model reference across CLAUDE.md, design.md, decisions.md.


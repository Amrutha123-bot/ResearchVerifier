# Handoff: Research Verifier (read this first)

Paste this whole file into any AI tool as the first message, or save it in the repo as `docs/handoff.md`. It replaces the earlier chat, which the new tool cannot see.

## Who and why

- Student at SRM University AP (B.Tech CSE) aiming for AI/ML Engineer internships. Product-based and service-based companies are both targets.
- Goal: a project that is measurably stronger than competitive resumes, whose evidence is real numbers (latency, accuracy, RAGAS scores), a live demo, a GitHub repo and some real users.
- Constraints: free tiers only. Laptop with a 4 GB GPU (Google Colab allowed for batch work). RAM and OS still unknown.
- Timeline: 15 days, Day 1 = 9 Dec 2026, Day 15 = 23 Dec 2026. DSA runs in parallel, 2 problems a day.
- Counselor's required stack: RAGAS, Tavily, FastAPI, Hugging Face, Docker (containerize everything), Kafka, RabbitMQ, Redis. Also learn distributed systems and microservices.
- Also wanted from the video list: Ollama, self-hosted n8n on Docker, n8n AI agents, LangGraph, a vector DB, tool/function calling, multimodal input, MCP, prompt writing, and understanding the whole deploy pipeline.

## Decision log

1. Started from a RAG chatbot over a handbook. Rejected as too common.
2. Considered a claim-verification engine, an LLM eval platform, a research analyst and a competitor-research pipeline.
3. Rejected the video's competitor-research project as the main one: it is no-code, relies on residential proxies to avoid blocking (terms-of-service risk), and shows little engineering. Proxies and scraping stay out.
4. Rejected the voice receptionist: the stack does not fit, and stronger competitor resumes already show voice work.
5. Chosen: **Research Verifier**, a multimodal claim-checking assistant. Every counselor-required tool has a real job in it.
6. Adding a tool only after its absence hurts. Each step must produce a measurement.

## Project

Users submit a claim as text, a PDF or a screenshot. A LangGraph agent decides whether to search the user's documents (Qdrant), the web (Tavily), or both. It returns a verdict (supported, refuted, not enough info) with cited evidence. Every verdict is scored in the background by RAGAS.

MVP only: text and image claims, document upload, cited verdict, background scores, 3 screens (submit, result, history).
Out of scope for now: voice, multi-user accounts, Kubernetes, fine-tuning.

## Services (4)

1. `gateway` (FastAPI): API, Redis rate limiting, job status.
2. `ingest-worker`: RabbitMQ consumer that chunks, embeds (Hugging Face bge-small) and stores in Qdrant.
3. `agent-service`: LangGraph agent with tools `search_docs`, `web_search`, `verify_claim`.
4. `eval-worker`: RabbitMQ consumer that runs RAGAS and stores scores.

## Tool jobs

| Tool | Job |
|---|---|
| Ollama | Local LLM (about 3B text) and a small vision model for screenshots |
| LangGraph | Agent graph: route, retrieve, verify, answer |
| Qdrant | Vector DB for documents |
| Hugging Face | Embeddings and reranker, run on CPU |
| Tavily | Web evidence when documents do not cover a claim |
| FastAPI | Gateway and service APIs |
| Redis | Verdict and Tavily cache, rate limits, job status |
| RabbitMQ | Commands: ingest and eval jobs, retries, dead-letter queue |
| Kafka | Events: `claim.submitted`, `verdict.issued`, `feedback.given`; replayable |
| RAGAS | Faithfulness and context precision scoring (judge: Colab or free API) |
| MCP server | Exposes tools to Claude Code; write tools need human approval |
| n8n | Intake (Telegram or email) and a weekly summary via an AI Agent node |
| Docker Compose, GitHub Actions | Reproducible startup, CI, deployment |

Kafka versus RabbitMQ, in one line: RabbitMQ carries "do this job" (one consumer, ack and retry). Kafka carries "this happened" (an event log many consumers can replay). At this scale the split is partly a learning choice, and the README should say so.

## Data model (database-independent)

Document, Chunk, Claim (text or image), Verdict (label, explanation, confidence), Evidence (doc or web, snippet), EvalScore (faithfulness, context precision), Feedback (rating).

## API

`POST /documents`, `POST /claims` (returns a job id), `GET /claims/{id}`, `POST /verdicts/{id}/feedback`, `GET /metrics`.

## Failure cases to design for

- Worker dies mid-job: redelivery with idempotent handling keyed by id.
- Tavily rate-limited: fall back to documents and mark the verdict "limited evidence".
- Model too slow: timeout and mark the claim failed.
- Eval lags behind: the answer returns first and scores arrive later.

## MCP server (video project #4)

Python MCP SDK. Read tools: `search_docs`, `web_search`, `verify_claim`. Write tools: `add_document`, `delete_document`, `correct_verdict`, each returning a pending action that a human must approve, with every approval or rejection logged. Write about 20 test calls (reads, approved writes, rejected writes, bad inputs) and record the measured pass rate.

## 15-day plan

| Days | Phase | Work |
|---|---|---|
| 1 | Design | Repo, design doc, diagram, wireframes, 10 golden claims, install Docker and Ollama |
| 2-3 | Foundations | Compose with Ollama and n8n, prompts, FastAPI gateway, model comparison |
| 4-6 | Agent core | Qdrant, ingestion, LangGraph, Tavily, hybrid retrieval and reranker, baseline accuracy |
| 7-9 | Distributed | Redis cache, RabbitMQ workers, chaos test (kill a worker, lose nothing) |
| 10-11 | Events and eval | Kafka events, RAGAS eval-worker, `/metrics` |
| 12-13 | MCP and vision | MCP server with approvals, screenshot input, n8n agent, ablation table, 10 real users |
| 14-15 | Ship | Locust load test, GitHub Actions, demo, README, write-up, demo video, resume |

Daily: 2 DSA problems and 5 lines in `LEARNINGS.md` (what it is, why it is here, what broke, what to say in an interview).

If behind, cut in this order: Kafka, then vision input, then deployment. Never cut RAGAS, the RabbitMQ worker, the chaos test or the MCP server.

## Evidence that must exist by Day 15 (measured only)

- Golden set of 40 hand-verified claims with sources.
- Ablation table: dense, hybrid, plus rerank, plus Tavily fallback, scored with RAGAS and accuracy.
- p50 and p95 latency with and without the cache; p95 at N concurrent users (Locust).
- Chaos-test write-up.
- MCP pass rate.
- Feedback from about 10 real users.
- Live demo or demo video, GitHub repo, 1-page engineering write-up.

## Resume notes

- Current resume has no metrics, a CRUD-style lead project (ChefKart), generic AI skills wording, and Education placed first.
- Fixes: add measured numbers, lead with the two strongest AI projects, name specifics (hybrid retrieval, reranking, RAGAS, queues), reorder to Education, Experience, Projects, Skills, Achievements, and add live demo links.
- Never invent a metric.

## Rules for any AI helping here

- Plan before writing code. One service at a time, with tests.
- Do not give code the student cannot explain. Teach each piece when asked.
- Only report numbers that were actually measured.
- Verify free-tier limits on each provider's current pricing page before depending on them.
- Keep proxies and terms-of-service-violating scraping out of the project.

## Still open

1. Laptop RAM (Kafka plus RabbitMQ, Redis, Qdrant and services want about 8 GB free).
2. Operating system (Windows with WSL2 or Linux).
3. Which hosted free LLM to use as a fallback (Groq, Gemini or OpenRouter).
4. Document domain for the demo (SRM AP handbook was the default).
5. Where to host the public demo within free limits.

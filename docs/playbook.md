# Research Verifier - Master Playbook v3.0

Updated: 2026-12-14
Status: Active

## Approved Scope

Primary project: General-purpose AI claim verification.
Secondary project: Competitor Intelligence (archived).
Budget: Free resources only.
Input: Text and PDF.
Output: Evidence-backed verdicts and cited reports.

## Mandatory Development Rules

- This revision overrides conflicting instructions below.
- docs/design.md defines the system architecture.
- docs/progress.md tracks progress and learning backlogs.
- Use Groq as the primary LLM provider.
- Retain Kafka, RabbitMQ, Redis, RAGAS, MCP and n8n.
- Use Qdrant, Hugging Face, Tavily and OpenAlex.
- Use FastAPI, PostgreSQL, Pydantic and SQLAlchemy.
- Use LangGraph, Docker, Streamlit, Pytest and Locust.
- Include GitHub Actions for continuous integration.
- No unauthorized scraping or paid proxies.
- No secrets in Git.
- No fabricated metrics or citations.
- Approve plans before implementing code.
- Build and test incrementally.
- Commit each working milestone.
- Record conceptual learning separately.
- Prioritize semester preparation.
- Avoid unnecessary scope changes.

## Master Implementation Checklist

### Day 1 - Foundation
- [x] Development environment
- [x] Git repository
- [x] Groq connectivity
- [x] Tavily connectivity
- [x] OpenAlex initial connectivity
- [x] PostgreSQL independent test
- [x] Redis independent test
- [x] RabbitMQ independent test
- [x] Qdrant independent test
- [x] FastAPI dependency health test
- [x] Original architecture drafted
- [x] Competitor intelligence documents archived
- [x] Original golden dataset restored
- [x] n8n Compose configuration present
- [ ] Finalize active documentation
- [ ] Record progress and learning backlogs
- [ ] Validate golden dataset
- [ ] Final Day 1 commit

### Day 2 - n8n and Groq
- [ ] Start and validate n8n
- [ ] Configure Groq credentials securely
- [ ] Build claim extraction workflow
- [ ] Define structured JSON output
- [ ] Test three sample inputs
- [ ] Test invalid input and malformed output
- [ ] Export workflow without secrets

### Day 3 - FastAPI and PostgreSQL
- [ ] Database models and schemas
- [ ] Persistent submissions and claims
- [ ] Claim review and approval endpoints
- [ ] Results and job status endpoints
- [ ] Gateway Dockerfile
- [ ] API and database tests

### Day 4 - Evidence Collection
- [ ] PDF text extraction
- [ ] Page-level source metadata
- [ ] Tavily web retrieval
- [ ] OpenAlex academic retrieval
- [ ] Source permissions and validation
- [ ] Expand golden dataset to 20 facts

### Day 5 - Qdrant and RAG
- [ ] Document chunking
- [ ] Hugging Face embeddings
- [ ] Vector indexing
- [ ] Semantic retrieval and metadata filters
- [ ] Retrieval quality tests
- [ ] Expand golden dataset to 30 facts

### Day 6 - LangGraph Agent
- [ ] Agent state and conditional routing
- [ ] Document, web and academic tools
- [ ] Bounded evidence retrieval
- [ ] Supported, refuted and insufficient verdicts
- [ ] Contradiction detection
- [ ] Structured citations
- [ ] Baseline evaluation
- [ ] Expand golden dataset to 40 facts
- [ ] Reserve 10 facts as held-out evaluation data

### Day 7 - Redis
- [ ] Application caching
- [ ] Cache invalidation
- [ ] Rate limiting
- [ ] Job status tracking
- [ ] Cached versus uncached latency

### Day 8 - RabbitMQ
- [x] Asynchronous ingestion jobs
- [ ] Asynchronous extraction and verification
- [x] Durable queues and persistent messages
- [x] Manual acknowledgements
- [ ] Idempotent workers
- [x] End-to-end asynchronous workflow (document-ingestion path only)

### Day 9 - Failure Recovery
- [ ] Bounded retries and exponential backoff
- [x] Dead-letter queues (controlled poison-message test)
- [ ] Worker crash and restart tests
- [ ] Duplicate delivery tests
- [ ] Provider failure and rate-limit tests

### Day 10 - Kafka
- [ ] Kafka broker
- [ ] Claim, verdict and feedback events
- [ ] Producers and consumers
- [ ] Consumer groups and offsets
- [ ] Event replay demonstration
- [ ] Core verification survives Kafka failure

### Day 11 - RAGAS
- [ ] Background evaluation worker
- [ ] Faithfulness evaluation
- [ ] Context precision evaluation
- [ ] Golden dataset accuracy
- [ ] Evaluation metrics endpoint
- [ ] Kafka evaluation event analytics and replay; preserve direct RabbitMQ eval.jobs without duplicate evaluation jobs
- [ ] Judge model and evaluation limitations

### Day 12 - MCP
- [ ] Read-only research tools
- [ ] Pending write operations
- [ ] Human approval and rejection
- [ ] Audit logs
- [ ] Approximately 20 tool tests
- [ ] Actual measured pass rate

### Day 13 - Optimization
- [ ] Dense retrieval baseline
- [ ] Hybrid retrieval experiment
- [ ] Reranking experiment
- [ ] Ablation studies
- [ ] Accuracy and latency comparison

### Day 14 - Application and Testing
- [ ] Streamlit interface
- [ ] Text and PDF submission
- [ ] Claim review
- [ ] Verdict and evidence display
- [ ] History and evaluation display
- [ ] Report export
- [ ] Locust load testing
- [ ] GitHub Actions
- [ ] Reproducible Docker setup

### Day 15 - Final Delivery
- [ ] Final end-to-end validation
- [ ] Measured results
- [ ] Architecture documentation
- [ ] README and quickstart
- [ ] Demonstration video
- [ ] Resume project description
- [ ] Interview preparation
- [ ] Document remaining limitations

## Completion Rules

Track implementation, validation and learning separately.
Independent connectivity tests do not establish full integration.
Unfinished tasks remain recorded until completed.
The original detailed playbook below is retained for reference.
Where instructions conflict, this revision and the active design
take precedence. Resolve remaining conflicts before implementation.

---

# Research Verifier: Step-by-Step Playbook

How to build the whole project with a coding agent doing most of the typing while you drive, check and learn. Save this as `docs/playbook.md`. It works with Claude Code, Gemini CLI, Copilot, Cursor or any other agent, so you can switch tools when a limit runs out.

Commands and model names below are from memory. If one fails, check that tool's current docs.

---

## Part 0. How to work (read once, follow every day)

### The loop, for every step

1. **Plan.** Tell the agent the goal and ask for a plan and a file list. Do not let it write code yet.
2. **Approve.** Read the plan. If you don't understand a part, ask. Trim anything outside today's goal.
3. **Build.** Let it write one small piece (one service or one feature).
4. **Run.** Run it yourself with the commands in "Check it works".
5. **Read the diff.** Run `git diff`. You do not need to understand every line, but you must be able to say what each file is for.
6. **Explain it back.** Ask the agent for 5 lines on what it wrote and why, then paste a version in your own words into `LEARNINGS.md`.
7. **Commit.** `git add -A && git commit -m "day N: what you did"`. Commit after every working step so you can always go back.

Rule: never commit something you can't summarize in two sentences.

### How to prompt (use this opening every time)

```
Read CLAUDE.md and docs/design.md first.
Goal: <one sentence>.
Plan first: list the files you will create or change and the steps. Do not write code until I say go.
Keep it simple. Do not add features I did not ask for.
```

After it builds:

```
Show me how to run it and how to test it. Then explain in 5 lines what you wrote and why, in simple words.
```

When something breaks:

```
Here is the command I ran: <command>
Here is the full error: <paste everything>
Here is the file involved: <path>
Explain the cause in simple words first, then propose the smallest fix.
```

### How to stretch your usage limits

- Use the strongest agent (Claude) for design, plans, reviewing and hard bugs. Use a second free tool (Gemini CLI, Copilot Free, Gemini in AI Studio) for boilerplate, Dockerfiles, tests and "explain this error".
- One small task per session. Start a fresh session (`/clear` in Claude Code) between tasks, and put the context in `CLAUDE.md` so you never re-explain.
- Point the agent at specific files instead of letting it search the whole repo.
- Paste the short error and the relevant snippet, not whole files or full logs.
- Ask for a plan before code. A wrong plan costs a few lines. Wrong code costs a whole session.
- Batch your questions into one message.
- When one tool runs out, open another and paste `docs/handoff.md` plus `CLAUDE.md` as the first message.
- Work on reading docs and `LEARNINGS.md` while a limit resets. That time still counts.

### CLAUDE.md template (create on Day 1, update as things change)

```
# Research Verifier
Multimodal claim-checking assistant. Users submit text, PDF or screenshot claims. A LangGraph agent searches documents (Qdrant) and the web (Tavily) and returns a cited verdict. RAGAS scores each answer in the background.

## Stack
Python 3.11, FastAPI, Postgres, Redis, RabbitMQ, Kafka, Qdrant, Ollama (runs on the host, not in Docker), LangGraph, Hugging Face sentence-transformers, RAGAS, MCP Python SDK, n8n, Docker Compose.

## Services (services/)
gateway, ingest_worker, agent_service, eval_worker, mcp_server

## Commands
- Start everything: docker compose up -d --build
- Logs: docker compose logs -f <service>
- Tests: pytest -q
- Lint: ruff check .

## Rules
- Plan first, then code, one service or feature at a time.
- Small functions, type hints, no new libraries without asking.
- Every worker handler must be idempotent (keyed by id).
- Never hardcode secrets. Use .env (and keep .env.example updated).
- Write a test for every new endpoint or worker.
- Report only measured numbers. Never invent metrics.
- Keep LLM access behind one interface (llm_client.py) so Ollama and hosted free tiers can be swapped by config.
- Ollama runs on the host. Containers reach it at http://host.docker.internal:11434.

## Status
(Update at the end of each day: what works, what is next.)
```

### Repo layout

```
research-verifier/
  CLAUDE.md  LEARNINGS.md  golden_set.csv  docker-compose.yml  .env.example
  docs/        design.md  handoff.md  playbook.md  results.md  chaos-test.md  mcp-tests.md
  common/      config.py  schemas.py  llm_client.py  db.py  redis_client.py  mq.py
  services/
    gateway/  agent_service/  ingest_worker/  eval_worker/  mcp_server/
  scripts/     ingest_sample.py  search_test.py  run_baseline.py  run_ablation.py  measure_latency.py
  loadtest/    locustfile.py
  ui/
  .github/workflows/ci.yml
```

### One design gap fixed

The earlier design had no relational database for claims, verdicts, evidence and scores. Add **Postgres** (`postgres:16-alpine`) in Compose and store those tables there. It is small enough for your RAM and the workers can share it safely.

---

## Day 1. Design and setup (tonight)

**Goal:** a repo, a design doc, and a working Docker and Ollama.

**Steps**
1. Install Git, Python 3.11 or newer, VS Code and Docker Desktop (on Windows, enable WSL2 when it asks).
2. Check Docker: `docker run hello-world`.
3. Install Ollama, then `ollama pull llama3.2:3b` and `ollama run llama3.2:3b "Say hi"`. While it runs, open another terminal and check `nvidia-smi` to see VRAM use.
4. Create a GitHub repo called `research-verifier`, clone it, create the folders from the layout above.
5. Create `CLAUDE.md` from the template and `LEARNINGS.md` (empty). Copy `HANDOFF.md` to `docs/handoff.md`, and use it to write `docs/design.md` (goal, users, user stories, data model, API list, failure cases).
6. Draw the architecture diagram in Excalidraw or Mermaid and save it in `docs/`.
7. Choose your **documents** for the demo (SRM AP handbook or regulations PDF are good) and save them in `data/`. Do not commit anything you are not allowed to share.
8. Start `golden_set.csv` with columns `id,claim,label,source,in_docs`. Write 10 claims: some true per the document, some false, some not covered at all (label `supported`, `refuted` or `not_enough_info`). Add the page or URL that proves each label.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Create the empty folder structure from the repo layout, a .gitignore for Python and Docker, a .env.example, and a README stub. No application code yet. Show me the tree.
```

**Check it works:** `docker run hello-world` prints a success message; `ollama run` answers; `git status` is clean after your first commit.

**Be able to explain:** What is a container versus an image? Why does Ollama run on the host instead of in Docker here? Why do you need a golden set before you build?

---

## Day 2. Docker Compose, n8n and the first LLM call

**Goal:** one command starts n8n, and an n8n workflow gets an answer from your local model.

**Steps**
1. Read the Docker Compose and n8n Docker pages from your Day 2 resources (45 minutes).
2. Create `docker-compose.yml` with n8n only (image `n8nio/n8n`, port 5678, a named volume for `/home/node/.n8n`). Keep Ollama on the host. On Linux, add `extra_hosts: ["host.docker.internal:host-gateway"]` to the n8n service.
3. `docker compose up -d`, then open `http://localhost:5678` and create the owner account.
4. Build a workflow: Manual Trigger, then HTTP Request node POSTing to `http://host.docker.internal:11434/api/generate` with body `{"model":"llama3.2:3b","prompt":"Is the Earth flat? Answer in one sentence.","stream":false}`.
5. Write the verdict prompt in a file `common/prompts.py` (system prompt: only use the provided evidence, answer with a label and a one-line reason, output JSON). Test it by hand on 5 claims from the golden set in the n8n workflow.

**Prompt for your agent (for the prompt file only)**
```
Read CLAUDE.md. Write a system prompt in common/prompts.py for a claim verifier. It must: use ONLY the provided evidence, return JSON {label, explanation, confidence, citations}, labels are supported|refuted|not_enough_info, and say not_enough_info when evidence is missing. Include 2 short few-shot examples. Explain each part of the prompt in comments.
```

**Check it works:** n8n shows the model's answer in the HTTP node output; the 5 test claims return valid JSON most of the time.

**Be able to explain:** What does `stream:false` do? Why tell the model to answer only from evidence? What does a few-shot example do?

**If it breaks:** `host.docker.internal` not resolving on Linux (add `extra_hosts`); Ollama not listening to the container (set `OLLAMA_HOST=0.0.0.0` and restart Ollama).

---

## Day 3. FastAPI gateway, Postgres and model choice

**Goal:** a gateway running in Docker with stub endpoints and a database.

**Steps**
1. Do the FastAPI tutorial through "Dependencies" (45 minutes).
2. Add Postgres to Compose. Add a `gateway` service with its own Dockerfile.
3. Build `/health`, `POST /claims` (stores a claim, returns an id and status `queued`), `GET /claims/{id}`. Create tables on startup (SQLAlchemy models for Document, Chunk, Claim, Verdict, Evidence, EvalScore, Feedback from the design doc).
4. Compare two 3B text models on 10 claims for quality, speed and VRAM (for example `llama3.2:3b` and `qwen2.5:3b`). Pick one and write the reason in `docs/results.md`.
5. Test one small vision model on one screenshot (Day 13 uses it). Note whether it fits in 4 GB.
6. Grow `golden_set.csv` to 20 claims.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: a FastAPI gateway service in services/gateway with a Dockerfile, added to docker-compose.yml together with Postgres. Endpoints: GET /health, POST /claims, GET /claims/{id}. Use Pydantic models and SQLAlchemy. Create tables from the data model in docs/design.md. Add pytest tests with a test database. Plan first.
```

**Check it works**
```
docker compose up -d --build
curl http://localhost:8000/health          (or open http://localhost:8000/docs)
pytest -q
```
Expected: `{"status":"ok"}`, the Swagger page lists your endpoints, tests pass, and the new claim is visible in Postgres (`docker compose exec postgres psql -U postgres -c "select * from claims;"`, adjust names to yours).

**Be able to explain:** What does Pydantic validate? What is a dependency in FastAPI? Why is the database a separate container?

---

## Day 4. Embeddings, chunking and Qdrant

**Goal:** documents go in, and a question returns the right chunk.

**Steps**
1. Read the sentence-transformers page and the Qdrant quickstart (45 minutes).
2. Add Qdrant to Compose (`qdrant/qdrant`, ports 6333 and 6334, a volume for storage).
3. Write the ingestion code: parse the PDF to text, split into chunks (about 500 tokens, 50 overlap), embed with `BAAI/bge-small-en-v1.5` on CPU, upsert into a Qdrant collection with metadata (document id, page).
4. Write `search_docs(query, k)`: embed the query, search Qdrant, return chunks with scores and page numbers.
5. Grow `golden_set.csv` to 30 claims.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: ingestion and search. Add Qdrant to docker-compose.yml. In common/ or services/ingest_worker write: parse a PDF to text, chunk it (500 tokens, 50 overlap), embed with sentence-transformers BAAI/bge-small-en-v1.5 on CPU, upsert to Qdrant with metadata (document_id, page). Write search_docs(query, k=5). Add scripts/ingest_sample.py and scripts/search_test.py. Plan first.
```

**Check it works**
```
python scripts/ingest_sample.py data/handbook.pdf
python scripts/search_test.py "what are the hostel timings"
```
Open `http://localhost:6333/dashboard` and see the collection and points. The top result should mention the right page for at least 4 of 5 questions you try.

**Be able to explain:** What is an embedding? What is cosine similarity? What happens if chunks are too big or too small?

---

## Day 5. LangGraph agent and tool calling

**Goal:** a claim goes through route, retrieve, verify and comes back with a cited verdict.

**Steps**
1. Read the LangGraph docs (state, nodes, edges, conditional edges) and the Ollama tool-calling post (45 minutes).
2. Create a Tavily account and put the key in `.env`. Write `web_search(query)` that returns snippets with URLs.
3. Build `services/agent_service` with this graph: `route` then `search_docs` and/or `web_search` then `verify` then `answer`. State holds claim, doc hits, web hits, verdict.
4. Start with a **simple deterministic router** (for example, if the best doc score is above a threshold use docs, else use the web). Small 3B models are unreliable at tool selection, so use the LLM only for the final verdict, with a JSON output and a validator.
5. Run it on 10 golden claims and read every wrong answer to see why.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: services/agent_service with a LangGraph graph: route -> retrieve (search_docs and/or Tavily web_search) -> verify -> answer. Use a deterministic router based on the top doc score. Use the LLM (via common/llm_client.py, Ollama on the host) only in the verify node and return JSON {label, explanation, confidence, citations}. Validate the JSON with Pydantic and retry once on invalid output. Add a script that runs 10 claims from golden_set.csv and prints claim, label, expected label, and sources. Plan first.
```

**Check it works:** run the script. You should see a label and cited sources for every claim, and invalid JSON should be rare.

**Be able to explain:** What is state in LangGraph? What is a conditional edge? Why is a deterministic router sometimes better than an LLM router on a small model?

---

## Day 6. Retrieval quality and the baseline

**Goal:** better retrieval, a confidence rule, and your first measured accuracy.

**Steps**
1. Read about BM25 versus dense search and rerankers (45 minutes).
2. Add BM25 (`rank_bm25`) and combine its results with the Qdrant results (reciprocal rank fusion is simple and works well).
3. Add the `bge-reranker-base` cross-encoder on CPU to rerank the top results.
4. Add a confidence threshold: if the best reranked score is below it, fall back to Tavily and mark the evidence source as web.
5. Finish `golden_set.csv` at 40 claims.
6. Write `scripts/run_baseline.py`: run all claims, compute accuracy and per-label precision and recall, and write the table to `docs/results.md`. Run it for the plain dense version first. This is your "before" number.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: improve retrieval. Add BM25 (rank_bm25) fused with Qdrant results using reciprocal rank fusion, then rerank with BAAI/bge-reranker-base on CPU. Make each step switchable by config flags (USE_HYBRID, USE_RERANK, USE_WEB_FALLBACK). Write scripts/run_baseline.py that runs golden_set.csv through the agent with the current flags, prints accuracy and per-label precision/recall, and appends a dated row to docs/results.md. Plan first.
```

**Check it works:** `python scripts/run_baseline.py` prints an accuracy number and updates `docs/results.md`. Run it once per flag combination and keep every row.

**Be able to explain:** Why is hybrid search better than dense alone for names and numbers? What does a reranker do that an embedding does not? How would you choose the threshold?

---

## Day 7. Redis cache, rate limiting and latency numbers

**Goal:** repeat claims are fast, abuse is limited, and you have latency numbers.

**Steps**
1. Read the Redis University intro and the redis-py docs (45 minutes).
2. Add Redis to Compose.
3. Cache verdicts under `verdict:{sha256 of the normalized claim}` with a TTL (for example 24 hours). Cache Tavily results too.
4. Add a rate limiter in the gateway (a counter with `INCR` and `EXPIRE` per client per minute) returning HTTP 429 when exceeded.
5. Store job status in Redis (`job:{id}` hash: status, updated_at).
6. Write `scripts/measure_latency.py` that sends 50 requests (with and without cache) and prints p50, p95 and the cache hit rate. Save the numbers to `docs/results.md`.
7. Buffer time: fix bugs, write missing tests, commit.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: add Redis. Cache verdicts keyed by sha256 of the normalized claim with a 24h TTL, cache Tavily responses, add a per-client rate limiter (INCR + EXPIRE, 429 on exceed), and store job status in a Redis hash. Add scripts/measure_latency.py printing p50, p95 and cache hit rate for 50 requests. Add tests. Plan first.
```

**Check it works:** call the same claim twice, and the second response is much faster. `docker compose exec redis redis-cli keys '*'` shows your keys and `ttl <key>` shows the countdown. Hitting the endpoint too fast returns 429.

**Be able to explain:** What is a TTL and why set one? Why normalize the claim before hashing? What happens to the cache when the evidence documents change?

---

## Day 8. RabbitMQ workers

**Goal:** uploads and claim checks run in background workers instead of blocking the API.

**Steps**
1. Read the RabbitMQ tutorials 1 to 4 (work queues, pub/sub, routing) and the reliability guide (60 minutes).
2. Add RabbitMQ to Compose using the `rabbitmq:3-management` image (management UI at `http://localhost:15672`, default login guest/guest).
3. Create the queues `ingest.jobs` and `claim.verify` as **durable**, publish messages as **persistent**, use **manual acknowledgement** and `prefetch=1` in workers.
4. `POST /documents` saves the file and publishes an ingest job. `ingest_worker` consumes it and runs Day 4's ingestion.
5. `POST /claims` publishes a `claim.verify` job. `agent_service` consumes it and writes the verdict to Postgres.
6. Make every handler idempotent: check whether the result already exists (or use a Redis `SET NX` lock keyed by job id) before doing work.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: add RabbitMQ (image rabbitmq:3-management). Create durable queues ingest.jobs and claim.verify, persistent messages, manual ack, prefetch=1. Gateway publishes jobs and returns a job id immediately. ingest_worker and agent_service consume them. Make handlers idempotent keyed by job id. Put shared MQ code in common/mq.py. Add tests for the idempotency logic. Plan first.
```

**Check it works:** upload a large PDF. The API returns immediately, the worker logs show processing, and the RabbitMQ UI shows messages moving through the queue. `GET /claims/{id}` goes from `queued` to `done`.

**Verified implementation boundary (2026-12-25):** The document-ingestion path is asynchronous and verified end to end: `POST /documents` returns HTTP 202, the worker processes the PDF, PostgreSQL records `indexed`, and Qdrant contains the expected vectors. The ingestion queue is `document_ingestion`; its durable dead-letter queue is `document_ingestion_dlq`. Successful processing uses manual ACK; a controlled missing-file job was rejected and routed to the DLQ. Asynchronous claim verification is not implemented/verified in this checkpoint. Duplicate-delivery idempotency and worker-crash recovery are also not yet proven. The compact checklist items for asynchronous extraction/verification and idempotent workers therefore remain unchecked.

**Be able to explain:** What does an ack mean? What happens to an unacked message if the worker dies? Why is `prefetch=1` useful?

---

## Day 9. Break it on purpose (the chaos test)

**Goal:** prove nothing is lost or duplicated when things fail.

**Steps**
1. Add a dead-letter exchange and queue for messages that fail repeatedly, with retries and backoff (a retry counter in the message headers, or the `tenacity` library inside the handler).
2. **Chaos test 1:** submit 20 jobs, kill the worker mid-way (`docker compose kill ingest_worker`), watch the unacked messages return to the queue in the RabbitMQ UI, restart the worker, and confirm all 20 finish exactly once.
3. **Chaos test 2:** send a poison message (bad file), confirm it lands in the dead-letter queue instead of looping forever.
4. **Chaos test 3:** simulate Tavily failing (wrong key or blocked). The verdict should return with "limited evidence" using documents only.
5. Add a model timeout so a stuck LLM call marks the claim `failed` instead of hanging forever.
6. Write what you did and what you saw in `docs/chaos-test.md`, with screenshots.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: failure handling. Add a dead-letter queue for messages that fail 3 times with exponential backoff, a Tavily failure fallback that returns "limited evidence", and an LLM call timeout that marks the claim failed. Write scripts/chaos_submit.py that submits N jobs and a script that verifies each job id has exactly one result. Plan first.
```

**Check it works:** run the chaos steps and compare counts (jobs submitted versus results in Postgres). They must match with no duplicates.

**Be able to explain:** What does at-least-once delivery mean, and why does it require idempotency? What is a dead-letter queue for? What is a poison message?

---

## Day 10. Kafka events

**Goal:** every important thing that happens is written to an event log you can replay.

**Steps**
1. Read Kafka 101 (topics, partitions, consumer groups, offsets) and the quickstart (60 minutes).
2. Add Kafka to Compose using the official `apache/kafka` image in single-node KRaft mode, and limit memory with `KAFKA_HEAP_OPTS: "-Xmx512m -Xms512m"`. If RAM is short, this is the first thing you cut.
3. Produce `claim.submitted` (gateway), `verdict.issued` (agent_service), `feedback.given` (gateway) with a JSON payload that includes ids and a timestamp.
4. Write a small consumer in its own group that logs the events.
5. Replay: start a new consumer group from the earliest offset and see old events again.
6. Write your own explanation of Kafka versus RabbitMQ in `LEARNINGS.md`.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: add Kafka (apache/kafka image, single node KRaft, heap limited to 512m). Produce events claim.submitted, verdict.issued, feedback.given with JSON payloads {event_id, claim_id, ts, ...}. Use confluent-kafka. Write services/eval_worker/consumer.py that reads verdict.issued in consumer group "eval". Keep the producer code in common/events.py. Plan first.
```

**Check it works**
```
docker compose exec kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic verdict.issued --from-beginning
```
Submit a claim, and the event appears. Restart the consumer with a new group, and the old events replay.

**Be able to explain:** What is a partition? What is a consumer group? What is an offset? Why can many consumers read the same Kafka topic but not the same RabbitMQ message?

---

## Day 11. RAGAS evaluation

**Goal:** every verdict gets a quality score in the background.

**Steps**
1. Read the RAGAS docs on metrics (faithfulness, answer relevancy, context precision and recall) (60 minutes). Check the version you install, because the API changes between versions.
2. Choose a judge LLM. A 3B local model is a noisy judge. Use a free hosted API (Groq or Gemini) with rate limits in mind, or run the eval in Colab for batch runs.
3. Build `eval_worker`: the Kafka consumer reads `verdict.issued`, publishes an `eval.run` job to RabbitMQ, the worker runs RAGAS with the question, answer, retrieved contexts and the reference where you have one, and stores an EvalScore row.
4. Add `GET /metrics` returning average scores, latency percentiles and cache hit rate.
5. Run the whole golden set and record the scores in `docs/results.md`. Mention which judge model you used.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: eval_worker. Kafka consumer (group "eval") reads verdict.issued and publishes eval.run jobs to RabbitMQ. A worker consumes eval.run and scores faithfulness and context precision with RAGAS using a judge LLM configured by env var (JUDGE_PROVIDER, JUDGE_MODEL). Read the docs of the installed RAGAS version before coding. Store EvalScore in Postgres. Add GET /metrics. Handle judge rate limits with retries and sleeps. Plan first.
```

**Check it works:** submit a claim, wait, then `GET /metrics` shows a score. The database has an EvalScore row for each verdict.

**Be able to explain:** What does faithfulness measure? What does context precision measure? Why can a 3B judge be unreliable?

---

## Day 12. MCP server with approval for writes

**Goal:** Claude Code can call your system as tools, and risky actions need a human.

**Steps**
1. Read the MCP intro, the Python SDK README and the Claude Code MCP page (60 minutes).
2. Build `services/mcp_server` with the Python SDK (its `FastMCP` helper is the simplest way to start). Read-only tools: `search_docs`, `web_search`, `verify_claim`.
3. Write tools: `add_document`, `delete_document`, `correct_verdict`. Each one creates a **pending action** (stored in Postgres or Redis) and returns its id. It does not change anything yet.
4. Approval must **not** be an MCP tool, or the model could approve its own action. Approve through a separate path, such as a gateway endpoint or a CLI command (`python -m services.mcp_server.approve <id>`) that you run yourself. Log every approval and rejection.
5. Connect it to Claude Code (for example `claude mcp add research-verifier -- python -m services.mcp_server`; check the current syntax in the docs) and try each tool.
6. Write about 20 test calls: normal reads, writes with approval, writes rejected, and bad inputs. Record how many behave correctly in `docs/mcp-tests.md`. That is your pass rate.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: services/mcp_server using the MCP Python SDK. Read tools: search_docs, web_search, verify_claim. Write tools: add_document, delete_document, correct_verdict, which only create a pending action and return its id. Approval is NOT an MCP tool: implement it as a gateway endpoint and a CLI command, and log every decision. Write pytest tests with at least 20 cases (reads, approved writes, rejected writes, invalid input) and print a pass-rate summary. Plan first.
```

**Check it works:** in Claude Code, ask it to search your documents and it calls your tool. Ask it to delete a document and it gets a pending id, and the document is still there until you approve it yourself.

**Be able to explain:** What is MCP and what problem does it solve? Why must approval be outside the model's reach? What can go wrong if a tool deletes data directly?

---

## Day 13. Vision, n8n assistant, ablation and real users

**Goal:** screenshot claims work, n8n becomes your assistant front door, and you have your key results table.

**Steps**
1. **Vision:** add `POST /claims` support for an image. Send the image to a small Ollama vision model (for example `gemma3:4b`, if it fits your GPU) with the prompt "Transcribe the factual claim made in this image", then verify that text like any other claim.
2. **n8n:** build a workflow with a Telegram or email trigger, an HTTP Request to your gateway, a short wait and poll for the result, then a reply. Add an n8n AI Agent node that uses your gateway as a tool, and a weekly summary of your checked claims.
3. **Ablation:** write `scripts/run_ablation.py` to run the golden set with each combination of flags (dense only, hybrid, hybrid plus rerank, plus web fallback). Record accuracy, RAGAS scores and latency for each in a table in `docs/results.md`.
4. **Real users:** share the Telegram bot or a link with 10 people. Add a thumbs up or down that sends `feedback.given`. Keep their feedback.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: (1) image claims: accept an image in POST /claims, extract the claim text with an Ollama vision model (config VISION_MODEL), then run the normal pipeline; (2) scripts/run_ablation.py that runs golden_set.csv for each flag combination and writes a markdown results table with accuracy, mean faithfulness and p50/p95 latency. Plan first.
```

**Check it works:** send a screenshot of a claim and get a verdict. `docs/results.md` has a table with one row per configuration.

**Be able to explain:** Which step improved accuracy most and why? Where did it get worse? What did your users say?

---

## Day 14. Load test, CI and deployment

**Goal:** a measured load number, a CI pipeline, and something others can open.

**Steps**
1. Read the Locust quickstart (30 minutes).
2. Write `loadtest/locustfile.py` that posts claims and polls results. Run:
   `locust -f loadtest/locustfile.py --headless -u 20 -r 2 -t 1m --host http://localhost:8000`
   Record p50, p95 and failure rate. Try a few user counts.
3. Add `.github/workflows/ci.yml`: install dependencies, run `ruff check .`, run `pytest -q`, and `docker compose build`.
4. **Deployment, honestly:** the full stack (Kafka, RabbitMQ, Redis, Qdrant, Postgres, Ollama) will not fit a free host. Pick one of these and say which in the README:
   - a small public UI (for example on a Hugging Face Space) calling a lightweight mode, or
   - the full stack running locally, shown through a recorded demo video, with CI proving it builds.
5. Build the 3-screen UI (submit, result, history) if you have not already.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: (1) loadtest/locustfile.py that submits claims and polls /claims/{id}; (2) .github/workflows/ci.yml that installs deps, runs ruff and pytest, and builds the Docker images. Keep it simple. Plan first.
```

**Check it works:** the Locust report gives p95 latency and failures. The CI badge turns green on GitHub.

**Be able to explain:** What does p95 mean? Where does the system bottleneck first, and how do you know? What does CI protect you from?

---

## Day 15. Write-up, demo and resume

**Goal:** make the work visible and defensible.

**Steps**
1. **README:** one-paragraph pitch, the architecture diagram, a 3-command quickstart, the results table, a "Known limits" section (small local model, noisy judge, free-tier limits, partial deployment, scraping and proxies deliberately excluded) and links to the docs.
2. **1-page engineering report:** the problem, the design, the ablation table, the chaos test result, what failed and what you would do next.
3. **2-minute demo video:** 15 seconds pitch, 60 seconds live demo (text claim, screenshot claim, a cited verdict), 20 seconds architecture, 25 seconds results and one honest limitation.
4. **Resume bullets (fill with measured numbers only):**
   - Built a multimodal claim-verification system (LangGraph, Qdrant, Tavily, FastAPI) that checks text and screenshot claims against documents and the web, reaching **[X]%** accuracy on a **[40]**-claim hand-verified set.
   - Improved faithfulness from **[A]** to **[B]** (RAGAS) with hybrid retrieval and reranking, at **[N] ms** p95 latency, validated by an ablation across **[4]** configurations.
   - Designed an event-driven pipeline (RabbitMQ jobs, Kafka events, Redis cache) that processed **[N]** jobs through worker kills with no lost or duplicate results.
   - Built an MCP server exposing the system to Claude Code, with human approval for writes, and a **[X/20]** test pass rate.
5. **Rehearse** the walkthrough out loud, and answer these without notes:
   - Why both Kafka and RabbitMQ? (Be honest that part of the reason is learning.)
   - What happens if a worker crashes mid-job?
   - Why a deterministic router?
   - How do you know your system is better than plain RAG? (Point to the ablation.)
   - What would you change to scale to 100x the traffic?
   - How does your MCP approval prevent a model from deleting data?
   - Where does it fail, and why?

**Check it works:** a friend clones the repo, follows the README, and gets it running with no help from you.

---

## Daily routine (about 8 hours total)

| Time | What |
|---|---|
| 45 min | Read that day's resources |
| 4 to 5 h | Build with the loop from Part 0 |
| 20 min | `LEARNINGS.md`: what it is, why it is here, what broke, what you would say in an interview |
| 1.5 h | DSA, 2 problems |

If you fall behind, cut Kafka, then vision, then deployment. Keep RAGAS, the RabbitMQ worker, the chaos test and the MCP server.

---

# Part A. The tool relay (which agent does what)

No single agent will last all 15 days, so plan a relay. Each tool has a job, and your repo carries the context between them.

## Your tools and their jobs

| Tool | Job in this project | Use it when |
|---|---|---|
| Claude Code | Design, plans, reviewing diffs, hard bugs | Start of each day, and anything that failed twice elsewhere |
| Antigravity | Building a whole feature from an approved plan | Big chunks, such as "add the RabbitMQ worker" |
| Gemini CLI | Cheap terminal work: boilerplate, Dockerfiles, tests, explaining errors | Daily workhorse and first fallback |
| Cursor | Small edits in the file you are looking at | You already know which file to change |
| Whisper Flow | Dictating prompts, questions and LEARNINGS.md notes | When typing is the slow part. Keep the prompt structure anyway |

Free limits change often. On the date this was written, Antigravity's free plan gave a weekly quota and weekly rate limit with no published numbers, and one model. Its page says limits depend on capacity and on how much work the agent does, and that they may change. Spend 10 minutes at the start of Day 1 checking the current limits of every tool, then fill this in:

| Phase | First choice | Fallback 1 | Fallback 2 |
|---|---|---|---|
| Plans and design | | | |
| Building features | | | |
| Small edits | | | |
| Debugging | | | |
| Reviewing a diff | | | |

## Extra agents on GitHub (open source, bring your own model or key)

Useful when your main tools run out. They need a model: a free hosted API key (Gemini API, Groq) or a local model. A 3B model on your 4 GB GPU is weak for coding, so prefer a hosted free key for these.

| Agent | What it is | Good for |
|---|---|---|
| Aider | Terminal pair programmer that commits each AI edit to Git, with diff and undo | Small focused tasks and safe, reversible edits. A good fit for a beginner |
| Cline | VS Code agent that asks approval at each step | Learning what the agent is doing, because you approve every action |
| OpenCode | Terminal, desktop and web agent that works with many model providers and MCP | Switching models freely |
| Continue | VS Code and JetBrains extension with chat, edit and autocomplete | Editor help without leaving the IDE |
| Codex CLI | OpenAI's open-source terminal agent | If you have a ChatGPT login or an OpenAI key |
| OpenHands | Runs agent tasks inside a sandbox, with an SDK for custom setups | Learning how sandboxed agents work (more setup) |
| Kilo Code | IDE extension with modes and review features | A Cline-style alternative |

Roo Code, a popular Cline fork, reportedly ended its official extension and cloud service in May 2026, with community forks continuing. Check before you rely on it.

## What keeps the relay working

1. `docs/design.md` is the only authority on architecture. Nobody redesigns mid-sprint.
2. Keep one context file. Copy the content of `CLAUDE.md` into `GEMINI.md` and `AGENTS.md` too, because tools look for different names. In the first message to any tool say: "Read CLAUDE.md and docs/design.md first."
3. Git is the handoff. Commit after every working step with a clear message.
4. One tool edits at a time. If you must use two, give each its own git branch.
5. Tests and `ruff` are the shared referee. Different models write in different styles, and passing tests are what count.
6. A different tool reviews each piece: paste the diff and ask "find bugs and anything that breaks the CLAUDE.md rules."
7. Never paste secrets. Keep keys in `.env`, keep `.env` in `.gitignore`, and check each tool's data policy if it matters to you.

## When a tool hits its limit mid-task

Send the current tool this, then commit and open the next tool:

```
Update the Status section of CLAUDE.md: what is done and working, what is failing (with the exact error), the next step, and the files I touched. Do not change anything else.
```

Next tool's first message: "Read CLAUDE.md and docs/design.md. Continue from the Status section. Plan first."

## A daily rhythm

1. Morning (Claude Code): read the day's entry here, get a plan, trim it to today's goal.
2. Build (Antigravity or Gemini CLI): give it the approved plan, run the code, read the diff, commit.
3. Small fixes (Cursor): rename, tweak and tidy.
4. Stuck: give the failing command and error to Gemini first. After two failed tries, take it to Claude Code.
5. Evening: dictate your LEARNINGS.md notes with Whisper Flow, then ask any tool to turn them into five clean lines.

---

# Part B. The tech map and how to learn it

Nobody masters all of this. The way to get strong is to go deep on one stack (the one in this project), keep a map of everything around it, and add one new tool at a time. Everything below is marked with a tier:

- **Tier 1:** in this sprint. Learn deeply.
- **Tier 2:** learn in the 30 days after the sprint, each attached to one small project.
- **Tier 3:** know what it is and when to use it. Learn when a job or project needs it.

Tool names and versions move quickly. Treat this as a map, and check each project's own docs before you build on it.

## 1. Agent and LLM frameworks

| Tool | What it does | Tier |
|---|---|---|
| LangGraph | Stateful agent graphs with branching and loops | 1 |
| LlamaIndex | Data ingestion and retrieval toolkit for LLM apps | 2 |
| PydanticAI | Type-safe agents with validated structured outputs | 2 |
| DSPy | Treats prompts as programs that can be optimized against a metric | 3 |
| CrewAI, AutoGen | Multi-agent orchestration frameworks | 3 |
| OpenAI Agents SDK, Claude Agent SDK | Vendor SDKs for building agents | 3 |

## 2. Retrieval, vector databases and graphs

| Tool | What it does | Tier |
|---|---|---|
| Qdrant | Vector database | 1 |
| BM25 and rerankers (bge-reranker) | Keyword search and result reranking | 1 |
| pgvector | Vector search inside Postgres, handy when you already run Postgres | 2 |
| Chroma, FAISS | Lightweight local vector stores | 2 |
| Weaviate, Milvus | Larger vector databases | 3 |
| Neo4j and GraphRAG | Graph database and retrieval over entity graphs | 2 |
| Graphiti | Open-source Python framework (Apache-2.0) that builds temporal knowledge graphs for agents. It adds new data incrementally and marks old facts as no longer valid instead of deleting them. Supports Neo4j, FalkorDB and Amazon Neptune. Smaller models may produce schema errors, which matters on your 4 GB GPU | 2 |
| LightRAG | Graph-style RAG that your internship resume already mentions | 2 |

"Graphine" in your message: I assumed you meant Graphiti or graph databases generally. Tell me if you meant something else.

A good Tier 2 project: add Graphiti to Research Verifier so claims about the same entity over time ("hostel fee in 2025 versus 2026") are tracked as changing facts.

## 3. Running models

| Tool | What it does | Tier |
|---|---|---|
| Ollama | Simple local model runner | 1 |
| Hugging Face Transformers and sentence-transformers | Model loading and embeddings | 1 |
| llama.cpp and LM Studio | Lower-level and GUI local runners | 2 |
| vLLM | High-throughput model serving on GPU servers | 2 (concepts), 3 (hands-on, needs a bigger GPU) |
| ONNX Runtime | Fast CPU and edge inference (as on your Palm Vein project) | 2 |
| LoRA, PEFT, TRL, Unsloth | Fine-tuning methods and libraries, usable in free Colab | 2 |
| OCR (Tesseract, PaddleOCR) | Extract text from images. For screenshot claims, try OCR first and a vision model second, since it uses far less VRAM | 2 |
| Whisper | Speech to text | 3 |

## 4. Evaluation and observability

| Tool | What it does | Tier |
|---|---|---|
| RAGAS | RAG metrics (faithfulness, context precision) | 1 |
| DeepEval, promptfoo | Test-style evaluation for LLM apps | 2 |
| Langfuse, Arize Phoenix, LangSmith | Tracing and monitoring LLM calls | 2 |
| OpenTelemetry, Prometheus, Grafana | General tracing, metrics and dashboards | 2 |

A strong Tier 2 move is to add Langfuse or Phoenix tracing to Research Verifier and show a trace screenshot in your README.

## 5. Messaging, data and infrastructure

| Tool | What it does | Tier |
|---|---|---|
| Redis, RabbitMQ, Kafka, Postgres, Docker Compose | Your sprint stack | 1 |
| GitHub Actions | CI | 1 |
| Celery | Python task queue (often over RabbitMQ or Redis) | 2 |
| Temporal | Durable workflows with retries and state | 2 |
| Airflow, Prefect | Scheduled data pipelines | 3 |
| NATS | Lightweight messaging | 3 |
| Kubernetes, Terraform | Orchestration and infrastructure as code | 3 (after Docker is solid) |
| AWS basics (EC2, S3, IAM) | Cloud fundamentals for service companies | 2 |

## 6. Sandboxes (running untrusted or AI-written code safely)

A sandbox runs code in an isolated environment so a mistake or attack cannot touch your machine. Agents that write and run code need one.

| Option | Notes | Tier |
|---|---|---|
| Docker with limits | Run code with `docker run --rm --network none --memory 256m --cpus 0.5 <image> <command>`. Free and the best way to learn the idea | 2 |
| E2B | Hosted Firecracker microVM sandboxes with an SDK, popular for prototypes | 3 |
| Vercel Sandbox | Firecracker-based, billed through Vercel, short-lived runs | 3 |
| Modal | Serverless compute with sandboxes, strong for GPU and long jobs | 3 |
| Daytona | Full dev workspaces, good for agents that work on a repo and open PRs | 3 |
| OpenHands | Agent that runs tasks in a sandbox | 3 |

Optional stretch for Research Verifier after the sprint: add a "calculate" tool that runs model-written Python in a locked-down Docker container with no network, and test that it cannot read your files.

## 7. UI

| Tool | What it does | Tier |
|---|---|---|
| Streamlit or Gradio | Fastest way to a working UI in Python. Gradio fits Hugging Face Spaces | 1 (pick one for your UI) |
| Chainlit | Chat-style UI built for LLM apps | 2 |
| React with Next.js | Full frontend. You already have this skill | 2 |
| Tailwind CSS and shadcn/ui | Styling and a clean component set | 2 |
| Vercel AI SDK | Streaming chat UI helpers for JavaScript | 3 |
| v0, Lovable, Bolt | AI tools that generate UI from a description, useful for fast mockups | 3 |
| Figma | Design and wireframes | 3 |

For the sprint, build the 3-screen UI in Streamlit or Gradio so UI work costs one day, not three. Your resume already shows React.

## 8. Protocols and safety

| Topic | What to know | Tier |
|---|---|---|
| MCP | Standard way to expose tools to agents (in your sprint) | 1 |
| A2A | Protocol for agents talking to agents (already on your resume, so be ready to explain it) | 3 |
| Function calling and structured output | How models call tools reliably | 1 |
| Prompt injection and least privilege | Text from the web or a document can try to hijack the agent. Give tools the minimum power and gate writes behind approval | 1 (your MCP approval design) |

## 9. A 90-day order after the sprint

| Weeks | Focus | Output |
|---|---|---|
| Sprint (15 days) | Research Verifier, Tier 1 | Live demo, repo, resume bullets |
| 3 to 4 | Observability and evaluation: Langfuse or Phoenix, DeepEval | Traces and a test suite in the repo |
| 5 to 6 | Graph layer: Graphiti or Neo4j | Temporal fact tracking added to the project |
| 7 to 8 | Fine-tuning: LoRA on a small model in Colab | A small fine-tuned model with before and after metrics |
| 9 to 10 | Serving and sandbox: ONNX or llama.cpp, Docker code sandbox | Faster local inference and a safe code tool |
| 11 to 12 | Interview preparation: DSA, system design, project walkthroughs | Mock interviews |

Keep DSA going the whole time, 2 problems a day.

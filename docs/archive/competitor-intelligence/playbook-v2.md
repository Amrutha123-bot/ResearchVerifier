# Research Verifier: Step-by-Step Playbook

How to build the whole project with a coding agent doing most of the typing while you drive, check and learn. Save this as `docs/playbook.md`. It works with Claude Code, Gemini CLI, Copilot, Cursor or any other agent, so you can switch tools when a limit runs out.

Commands and model names below are from memory. If one fails, check that tool's current docs.

**Scope update (10 Dec 2026).** The project is now a competitor-intelligence tool. It collects public pricing and review data for a few competitors, compares it across countries, and checks every statement in its report against stored evidence. The days below replace the earlier claim-checking days. Groq replaces Ollama for now. The original handoff keeps the earlier plan for reference.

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
Competitor-intelligence tool. A collector gathers public pricing and review pages for a few competitors across several countries. A LangGraph agent compares them, verifies every statement in its report against stored page snapshots (Qdrant) and returns cited verdicts. RAGAS scores each answer in the background.

## Stack
Python 3.11, FastAPI, Postgres, Redis, RabbitMQ, Kafka, Qdrant, Groq (hosted LLM, free tier), LangGraph, Hugging Face sentence-transformers, RAGAS, MCP Python SDK, n8n, Docker Compose.

## Services (services/)
gateway, collector, ingest_worker, agent_service, eval_worker, mcp_server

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
- Keep LLM access behind one interface (llm_client.py) so providers can be swapped by config. Groq is the default; a small local model can be added later.
- Collector rules: public pages only, domain allowlist, check robots.txt and terms, 1 request per second per domain, clear User-Agent, record 403/429 as blocked and stop, no login or CAPTCHA bypass.
- The proxy adapter is OFF by default. Verify the exit country of every proxied fetch.
- Code does the arithmetic. The LLM writes wording and verifies statements.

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
    gateway/  collector/  agent_service/  ingest_worker/  eval_worker/  mcp_server/
  scripts/     search_test.py  run_baseline.py  run_ablation.py  measure_latency.py  chaos_submit.py
  loadtest/    locustfile.py
  ui/
  .github/workflows/ci.yml
```

### One design gap fixed

The earlier design had no relational database for claims, verdicts, evidence and scores. Add **Postgres** (`postgres:16-alpine`) in Compose and store those tables there. It is small enough for your RAM and the workers can share it safely.

---

## Day 1. Design and setup

**Goal:** a repo, a design doc, working tools, a tested Groq key, target sites you have checked, and your first 10 hand-checked facts.

**Steps**
1. Confirm Git, Python 3.11+, VS Code and Docker Desktop (WSL2) work. Run `docker run hello-world`.
2. Skip Ollama for now (too large for your disk). Create a free Groq API key, save it in `.env` (git-ignored) and make one small test call. Never paste the key into a chat.
3. Create the GitHub repo `research-verifier`, copy the starter files, create the folder layout and make the first commit.
4. Write `docs/design.md` for the new scope: goal, users, MVP user stories, data model, API list, the services (gateway, collector, agent_service, ingest_worker, eval_worker, mcp_server), failure cases and guardrails.
5. Choose **one product category with public pricing pages** (for example project-management or note-taking tools), **3 to 5 competitors** and **3 countries**. For each site, read `robots.txt` and the terms of use and record what you found in `docs/sources.md` (allowed, restricted, unclear). Drop any site that forbids automated access.
6. Start `golden_set.csv` with columns `id,competitor,country,fact,expected_value,source_url,checked_on`. Open the pricing pages yourself and write 10 facts (a plan price, its billing period, a plan limit). Record the date, the currency and whether tax is included, because prices change.
7. Draw the architecture in Excalidraw or Mermaid and save it in `docs/`.
8. Write 5 lines about Docker in `LEARNINGS.md`.
9. Commit. Do 2 DSA problems.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Create the empty folder structure from the repo layout (including services/collector), a .gitignore for Python and Docker, a .env.example with Groq and proxy placeholders (no real values), and a README stub. No application code yet. Show me the tree.
```

**Check it works:** `docker run hello-world` succeeds, one Groq test call returns text, `git status` is clean after your first commit, and `docs/sources.md` has a line for every site.

**Be able to explain:** Why check robots.txt and the terms before collecting anything? Why store the date, currency and tax note with every price? What is a container versus an image?

---

## Day 2. Docker Compose, n8n and the first Groq call

**Goal:** one command starts n8n, and an n8n workflow turns pricing-page text into JSON through Groq.

**Steps**
1. Read the Docker Compose and n8n Docker pages from your Day 2 resources (45 minutes).
2. Create `docker-compose.yml` with n8n only (image `n8nio/n8n`, port 5678, a named volume for `/home/node/.n8n`).
3. `docker compose up -d`, then open `http://localhost:5678` and create the owner account.
4. Build a workflow: Manual Trigger, then an HTTP Request node calling Groq's OpenAI-compatible chat endpoint (check the Groq docs for the exact URL and current model names). Store the key in n8n credentials, not in the workflow text.
5. Write the extraction prompt in `common/prompts.py`: use only the provided page text, return JSON `{plans:[{name, price, currency, period, tax_included, limits}]}`, and use `null` for anything not on the page.
6. Test it on 3 saved pricing pages by pasting their text into the workflow.

**Prompt for your agent (for the prompt file only)**
```
Read CLAUDE.md. Write a system prompt in common/prompts.py for extracting pricing from page text. Rules: use ONLY the provided text, return JSON {plans:[{name, price, currency, period, tax_included, limits}]}, use null when a value is absent, never guess. Include 2 short few-shot examples. Explain each part in comments.
```

**Check it works:** the n8n HTTP node shows valid JSON for all 3 pages, with nulls where the page is silent.

**Be able to explain:** Why tell the model to return null instead of guessing? What does a few-shot example do? Why keep keys in credentials or `.env`?

---

## Day 3. FastAPI gateway, Postgres and the schema

**Goal:** a gateway in Docker with a database that holds your data model.

**Steps**
1. Do the FastAPI tutorial through "Dependencies" (45 minutes).
2. Add Postgres to Compose and a `gateway` service with its own Dockerfile.
3. Build `/health`, `POST /competitors`, `POST /runs` (competitors and countries, returns an id with status `queued`), `GET /runs/{id}`.
4. Create the tables with SQLAlchemy: Competitor, Source, Snapshot (url, country, exit_country, fetched_at, text_hash, status), PriceObservation (plan, country, currency, amount, period, tax note, snapshot), Review, Statement, Verdict, Evidence, EvalScore, Feedback.
5. Compare two Groq models on extraction from 5 pages for correctness, speed and errors. Pick one and note why in `docs/results.md`. Check Groq's current rate limits.
6. Grow `golden_set.csv` to 20 facts.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: a FastAPI gateway in services/gateway with a Dockerfile, added to docker-compose.yml with Postgres. Endpoints: GET /health, POST /competitors, POST /runs, GET /runs/{id}. Use Pydantic models and SQLAlchemy. Create the tables from the data model in docs/design.md. Add pytest tests with a test database. Plan first.
```

**Check it works**
```
docker compose up -d --build
curl http://localhost:8000/health
pytest -q
```
Expected: `{"status":"ok"}`, the `/docs` page lists your endpoints, tests pass, and a created run shows up in Postgres.

**Be able to explain:** What does Pydantic validate? Why is Snapshot separate from PriceObservation? Why is the database its own container?

---

## Day 4. The collector

**Goal:** collect one competitor's public pages politely and turn them into stored price data.

**Steps**
1. Read the Tavily docs (search and extract), the Python `urllib.robotparser` page and the httpx docs (45 minutes).
2. Build `services/collector` with a domain allowlist in `config/sources.yaml`. Put the pricing and review URLs you checked on Day 1 there. Using a fixed URL list keeps results repeatable. Tavily can help you find extra pages.
3. Before every fetch: check `robots.txt`, send a clear User-Agent that names the project, and limit to 1 request per second per domain.
4. If a site returns 403 or 429, record `status=blocked` and stop. Do not retry around a block.
5. Save a Snapshot per page (text, sha256, timestamp, country, url).
6. Extract PriceObservation rows with Groq, validate them with Pydantic and keep nulls as nulls.
7. Define a `ProxyProvider` interface and implement only `NoProxy` for now. Your country is whatever your own connection is.
8. Compare the extracted values with your golden facts for this competitor.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: services/collector with collect(competitor, country). Use an allowlist in config/sources.yaml, check robots.txt with urllib.robotparser before every fetch, send a descriptive User-Agent, allow at most 1 request per second per domain, and on 403 or 429 record status=blocked and stop (no retries around a block). Save a Snapshot (text, sha256, timestamp, country, url). Extract PriceObservation with Groq structured output validated by Pydantic, null when absent. Add a ProxyProvider interface with only NoProxy implemented. Add tests using saved HTML fixtures. Plan first.
```

**Check it works:** run it for one competitor. Postgres shows a Snapshot and PriceObservation rows, and most extracted values match your golden facts.

**Be able to explain:** Why save the raw page text? Why record a block instead of retrying? What can the collector not see if a page loads prices with JavaScript?

---

## Day 5. Embeddings, Qdrant and evidence search

**Goal:** stored pages become searchable evidence.

**Steps**
1. Read the sentence-transformers page and the Qdrant quickstart (45 minutes).
2. Add Qdrant to Compose.
3. Chunk each snapshot (about 500 tokens, 50 overlap), embed with `BAAI/bge-small-en-v1.5` on CPU and upsert with metadata: competitor, country, url and snapshot id.
4. Write `search_evidence(query, competitor, country, k)` with payload filters.
5. Grow `golden_set.csv` to 30 facts.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: ingestion and search. Add Qdrant to docker-compose.yml. Chunk each Snapshot (500 tokens, 50 overlap), embed with sentence-transformers BAAI/bge-small-en-v1.5 on CPU, upsert with payload (competitor, country, url, snapshot_id). Write search_evidence(query, competitor=None, country=None, k=5) with payload filters. Add scripts/search_test.py. Plan first.
```

**Check it works:** `python scripts/search_test.py "Pro plan monthly price"` returns the right pricing chunk for at least 4 of 5 questions. Open `http://localhost:6333/dashboard` to see the points.

**Be able to explain:** What is an embedding? Why filter by competitor and country? What goes wrong if chunks are too small or too large?

---

## Day 6. Agent, comparison and baseline

**Goal:** a cited comparison report and your first measured accuracy.

**Steps**
1. Read the LangGraph docs (state, nodes, edges, conditional edges) (45 minutes).
2. Build the graph in `services/agent_service`: plan (which competitors and countries), retrieve evidence, draft statements, verify each statement, write the report.
3. Do the arithmetic in Python from PriceObservation rows (differences, percentages). The LLM writes the wording and does the verification, not the maths.
4. For any currency conversion, store the exchange-rate source and its date, or compare only within one currency.
5. Verification returns `supported`, `refuted` or `not_enough_info` with the cited chunks, using Groq with JSON output validated by Pydantic.
6. Finish `golden_set.csv` at 40 facts. Keep 10 aside and do not tune against them.
7. Write `scripts/run_baseline.py`: extraction accuracy against the golden facts and verification accuracy, saved to `docs/results.md` with the date and settings.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: services/agent_service with a LangGraph graph: plan -> retrieve (search_evidence) -> draft statements -> verify each statement -> write a markdown report. Compute price differences in Python from PriceObservation rows, not with the LLM. Verification uses Groq via common/llm_client.py and returns {label, explanation, citations} validated by Pydantic, with one retry on invalid output. Write scripts/run_baseline.py that scores extraction and verification against golden_set.csv and appends a dated row to docs/results.md. Plan first.
```

**Check it works:** `python scripts/run_baseline.py` prints accuracy numbers and updates `docs/results.md`. Read every wrong answer to see why.

**Be able to explain:** Why does code do the arithmetic and not the LLM? What does a conditional edge do? Why hold out 10 facts?

---

## Day 7. Redis cache and rate limits

**Goal:** repeat work is fast, and no target site is hit faster than your limit.

**Steps**
1. Read the Redis University intro and the redis-py docs (45 minutes).
2. Add Redis to Compose.
3. Cache snapshots by URL and country with a TTL, and cache verdicts by a hash of the normalized statement.
4. Rate-limit per target domain (the collector) and per API client (the gateway) with `INCR` and `EXPIRE`. Return 429 when exceeded.
5. Store job status in Redis.
6. Write `scripts/measure_latency.py` to report p50, p95 and the cache hit rate, with and without the cache, and save the numbers.
7. Buffer time: fix bugs, add missing tests, commit.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: add Redis. Cache Snapshots by (url, country) with a TTL, cache verdicts by sha256 of the normalized statement, add per-domain rate limiting in the collector and per-client rate limiting in the gateway (INCR + EXPIRE, 429 on exceed), and store job status in a Redis hash. Add scripts/measure_latency.py reporting p50, p95 and cache hit rate. Add tests. Plan first.
```

**Check it works:** a repeated run is much faster, `redis-cli keys '*'` shows keys with TTLs, and the collector never exceeds your per-domain limit.

**Be able to explain:** What is a TTL and why set one? Why is a cached price page stale after some time? Why rate-limit your own collector?

---

## Day 8. RabbitMQ workers

**Goal:** collecting and verifying run in background workers.

**Steps**
1. Read RabbitMQ tutorials 1 to 4 and the reliability guide (60 minutes).
2. Add RabbitMQ (`rabbitmq:3-management`) to Compose.
3. Create durable queues `collect.jobs`, `ingest.jobs` and `verify.jobs`. Publish persistent messages, use manual acks and `prefetch=1`.
4. `POST /runs` publishes one collect job per competitor and country and returns immediately.
5. The collector consumes collect jobs, then publishes ingest jobs. The ingest worker embeds snapshots. The agent service consumes verify jobs.
6. Make every handler idempotent by job id.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: add RabbitMQ (rabbitmq:3-management). Durable queues collect.jobs, ingest.jobs, verify.jobs, persistent messages, manual ack, prefetch=1. POST /runs publishes one collect job per competitor and country and returns a run id. The collector, ingest worker and agent service consume them. Make handlers idempotent keyed by job id. Shared code in common/mq.py. Add tests for the idempotency logic. Plan first.
```

**Check it works:** a run with several competitors returns instantly, worker logs show processing, and the RabbitMQ UI at `http://localhost:15672` shows messages moving.

**Be able to explain:** What does an ack mean? What happens to an unacked message if a worker dies? Why `prefetch=1`?

---

## Day 9. Break it on purpose

**Goal:** prove nothing is lost or duplicated when things fail.

**Steps**
1. Add a dead-letter exchange and queue, a retry counter and exponential backoff.
2. **Chaos test 1:** start a run with many jobs, kill the collector mid-way (`docker compose kill collector`), restart it, and confirm every job finishes exactly once.
3. **Chaos test 2:** send a poison page (huge or not HTML) and confirm it is dead-lettered and does not loop.
4. **Chaos test 3:** simulate a 403, a 429 and a Groq rate limit. The system should back off and record the status. It must never work around a block.
5. Add a model timeout so a stuck call marks the statement `failed`.
6. Write what you did and saw in `docs/chaos-test.md`, with screenshots.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: failure handling. Add a dead-letter queue for messages that fail 3 times with exponential backoff, record status=blocked on 403/429 (no evasion), back off on Groq rate limits, and add an LLM call timeout that marks the statement failed. Write scripts/chaos_submit.py that submits N jobs and a script that verifies each job id has exactly one result. Plan first.
```

**Check it works:** jobs submitted equals results in Postgres, with no duplicates, after killing and restarting a worker.

**Be able to explain:** What does at-least-once delivery mean and why does it need idempotency? What is a poison message? Why is backing off on a block the right behavior?

---

## Day 10. Kafka events

**Goal:** important events go into a log you can replay, and price changes are tracked.

**Steps**
1. Read Kafka 101 and the quickstart (60 minutes).
2. Add Kafka (`apache/kafka`, KRaft, single node) to Compose with the heap limited, for example `KAFKA_HEAP_OPTS: "-Xmx512m -Xms512m"`. On 8 GB RAM, start Kafka only when needed (Compose profile).
3. Produce `snapshot.created`, `price.observed`, `statement.verified` and `feedback.given` with ids and a timestamp.
4. Write a consumer that builds a price-change history table (when a plan's price changes between observations).
5. Replay from the earliest offset with a new consumer group.
6. Write your own Kafka versus RabbitMQ explanation in `LEARNINGS.md`.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: add Kafka (apache/kafka, single node KRaft, heap 512m, behind a Compose profile). Produce snapshot.created, price.observed, statement.verified, feedback.given as JSON {event_id, run_id, ts, ...} using confluent-kafka, with producer code in common/events.py. Write a consumer (group "history") that maintains a price_history table. Plan first.
```

**Check it works:** run the collector twice and the history table records a change when you edit a fixture price. A new consumer group replays old events.

**Be able to explain:** What is a partition, a consumer group, an offset? Why can many consumers read one Kafka topic but not one RabbitMQ message?

---

## Day 11. RAGAS evaluation

**Goal:** every report statement gets a groundedness score in the background.

**Steps**
1. Read the RAGAS docs on metrics (60 minutes) and check the version you install.
2. Choose a judge: a different Groq model from the one that writes the report, or Colab for batch runs. A weak judge gives noisy scores.
3. Build `eval_worker`: Kafka event, then a RabbitMQ eval job, then RAGAS on the statement with its cited chunks, then store an EvalScore.
4. Add `GET /metrics`: average scores, latency percentiles and cache hit rate.
5. Run all golden facts and record scores, sample size and judge model in `docs/results.md`.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: eval_worker. A Kafka consumer (group "eval") reads statement.verified and publishes eval.run jobs to RabbitMQ. The worker scores faithfulness and context precision with RAGAS using a judge configured by env vars (JUDGE_PROVIDER, JUDGE_MODEL). Read the installed RAGAS version's docs before coding. Store EvalScore in Postgres, add GET /metrics, and retry on judge rate limits. Plan first.
```

**Check it works:** run a comparison and `GET /metrics` later shows a score. There is an EvalScore row per verified statement.

**Be able to explain:** What does faithfulness measure? What does context precision measure? Why can a weak judge mislead you?

---

## Day 12. MCP server with approval for writes

**Goal:** Claude Code can use your system as tools, and risky actions need a human.

**Steps**
1. Read the MCP intro, the Python SDK README and the Claude Code MCP page (60 minutes).
2. Build `services/mcp_server`. Read tools: `search_evidence`, `get_price_history`, `compare_countries`.
3. Write tools: `add_competitor`, `delete_snapshot`, `correct_observation`. Each creates a **pending action** and returns its id. Nothing changes yet.
4. Approval is **not** an MCP tool. Approve through a CLI or a gateway endpoint you run yourself, and log every approval and rejection.
5. Connect it to Claude Code and call each tool.
6. Write about 20 test cases (reads, approved writes, rejected writes, bad inputs) and record the pass rate in `docs/mcp-tests.md`.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: services/mcp_server with the MCP Python SDK. Read tools: search_evidence, get_price_history, compare_countries. Write tools: add_competitor, delete_snapshot, correct_observation, which only create a pending action and return its id. Approval is NOT an MCP tool: implement it as a gateway endpoint and a CLI command, and log every decision. Write pytest tests with at least 20 cases and print a pass-rate summary. Plan first.
```

**Check it works:** in Claude Code, ask it to compare Pro-plan prices and it calls your tool. Ask it to delete a snapshot and it gets a pending id, and the snapshot stays until you approve.

**Be able to explain:** What problem does MCP solve? Why must approval be outside the model's reach? What could go wrong if a tool deleted data directly?

---

## Day 13. Countries, comparison and real users

**Goal:** compare the same public pages across countries, with a verified exit country, and test with real people.

**Steps**
1. Read the Part B section on ISP and proxy types, and the httpx proxy docs (45 minutes).
2. Implement `HttpProxy` behind the `ProxyProvider` interface. It is **off by default** and reads its settings from `.env`. Use it only on allowlisted sites that permit automated access. Never use it to get past a block, a login or a CAPTCHA.
3. Verify the exit country: call an IP-info service through the same proxy and store `exit_country` on the Snapshot. Reject any observation whose exit country does not match the requested country.
4. Log bytes used and stop at a budget you set (`PROXY_BUDGET_MB`). Pricing pages are small, so a modest budget goes far, but check your provider's pricing and minimum purchase first. If you do not buy any proxy, run your own country only and say so in the README.
5. Collect for 3 countries and build the comparison: plan by country, local price, converted price (rate source and date stored) and percent difference.
6. Run the ablation on golden facts: raw LLM extraction, then plus schema validation, then plus verification. Record accuracy for each.
7. Ask 10 people to review one report and rate it. Log their feedback through Kafka.
8. Optional: classify review sentiment with a small Hugging Face model, and report the sample size.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: country comparison. Implement HttpProxy(ProxyProvider) configured from env vars, OFF by default. After each proxied fetch, call an IP-info endpoint through the same proxy, store exit_country on the Snapshot, and reject observations whose exit_country differs from the requested country. Track bytes used and stop at PROXY_BUDGET_MB. Add GET /runs/{id}/comparison returning plan x country with local price, converted price (store the rate source and date) and percent difference. Allowlisted domains only, no CAPTCHA or login bypass. Add scripts/run_ablation.py. Plan first.
```

**Check it works:** the comparison table shows one row per plan and one column per country, each with a verified exit country. `docs/results.md` has the ablation table.

**Be able to explain:** What is the difference between residential, datacenter and ISP proxies? Why verify the exit country? Why can two countries show different prices (currency, tax, local plans, tests)? Why is the proxy off by default?

---

## Day 14. Load test, UI, CI and deployment

**Goal:** a measured load number, a usable UI, a CI pipeline and something others can open.

**Steps**
1. Read the Locust quickstart and the Streamlit basics (45 minutes).
2. Write `loadtest/locustfile.py` that creates runs and polls results. Run `locust -f loadtest/locustfile.py --headless -u 20 -r 2 -t 1m --host http://localhost:8000`. Record p50, p95 and failure rate.
3. Build a Streamlit page: choose competitors and countries, start a run, view the comparison table, statements with verdict badges, evidence links, and quality scores.
4. Add `.github/workflows/ci.yml`: install, `ruff check .`, `pytest -q`, `docker compose build`.
5. Deploy honestly: the full stack will not fit a free host. Publish a small demo (for example a Streamlit or Hugging Face Space reading stored results), or record the full local stack, and say which in the README.
6. Optional, cut first if behind: an n8n scheduled workflow that triggers a run and sends you a summary.

**Prompt for your agent**
```
Read CLAUDE.md and docs/design.md. Goal: (1) loadtest/locustfile.py that creates runs and polls GET /runs/{id}; (2) a Streamlit UI in ui/ showing the comparison table, statements with verdict badges and evidence links, and quality scores from GET /metrics; (3) .github/workflows/ci.yml running ruff, pytest and docker compose build. Keep it simple. Plan first.
```

**Check it works:** the Locust report gives p95 and failures, the UI shows a full comparison, and the CI badge turns green.

**Be able to explain:** What does p95 mean? Where does the system bottleneck first? What does CI protect you from?

---

## Day 15. Write-up, demo and resume

**Goal:** make the work visible and defensible.

**Steps**
1. **README:** a one-paragraph pitch, the architecture diagram, a 3-command quickstart, the results table, and an **Ethics and limits** section: public pages only, robots.txt and terms respected, rate limits, no CAPTCHA or login bypass, proxy off by default, prices vary by time, tax and currency, small sample sizes, a weak judge model.
2. **1-page engineering report:** the problem, the design, the ablation, the chaos test, what failed, what you would do next.
3. **2-minute demo video:** 15 seconds pitch, 60 seconds live demo (run a comparison, open a statement and its evidence), 20 seconds architecture, 25 seconds results and one honest limitation.
4. **Resume bullets (measured numbers only):**
   - Built a competitor-intelligence pipeline (FastAPI, RabbitMQ, Redis, Kafka, Postgres) that collects public pricing for **[N]** competitors across **[M]** countries and generates cited comparison reports.
   - Verified every report statement against stored page snapshots, reaching **[X]%** extraction accuracy on **[N]** hand-checked facts and RAGAS faithfulness of **[A]**, with an ablation across **[3]** configurations.
   - Proved reliability with a chaos test: **[N]** jobs through worker kills with no lost or duplicate results, and blocked pages handled by backing off, not by working around them.
   - Built an MCP server exposing the data to Claude Code with human approval for writes, passing **[X/20]** tests.
5. **Rehearse** out loud and answer without notes:
   - Why is the proxy optional and off by default?
   - How do you know an observation came from the country you asked for?
   - Why Kafka and RabbitMQ? (Be honest that part of the reason is learning.)
   - What happens if a collector crashes mid-job?
   - How do you know it is better than asking an LLM directly? (Point to the ablation.)
   - How does your MCP approval stop a model from deleting data?
   - Where does it fail, and why?

**Check it works:** a friend clones the repo, follows the README and gets it running without your help.

---

## Daily routine (about 8 hours total)

| Time | What |
|---|---|
| 45 min | Read that day's resources |
| 4 to 5 h | Build with the loop from Part 0 |
| 20 min | `LEARNINGS.md`: what it is, why it is here, what broke, what you would say in an interview |
| 1.5 h | DSA, 2 problems |

If you fall behind, cut the n8n summary, then the review-sentiment model, then Kafka, then deployment. Keep the collector, RAGAS, the RabbitMQ worker, the chaos test and the MCP server.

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
| Ollama | Simple local model runner (deferred: too large for your disk, add a tiny model later) | 2 |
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

## 10. ISP and proxy types for the country comparison

Your comparison asks the same public page what it shows to visitors in different countries. This section explains the options and how to compare them. Prices and provider policies change, so check each provider's current page.

| Option | What it is | Strengths | Weaknesses | Use it when |
|---|---|---|---|---|
| Your own connection (no proxy) | The IP your own internet provider (ISP) gives you | Free and honest | Shows only your country | Always, as your baseline |
| Datacenter proxy | IPs from cloud or hosting companies | Cheap and fast | Easy for sites to recognize, and location can be inaccurate | Testing and low-risk public pages |
| Residential proxy | IPs of real home connections assigned by ISPs, often rotating | Looks like a normal visitor, many countries | Often billed per GB, speed varies, check how the provider sources its IPs | Geo-comparison of public pages that permit automated access |
| ISP proxy (static residential) | IPs registered to an ISP but hosted in datacenters | Stable, fast, fixed IP | Fewer locations, often billed per IP | Repeated checks from one country |
| Mobile proxy | IPs from mobile carriers | Highest trust | Most expensive, overkill here | Almost never for this project |

**How to compare providers before you pay**
- Price per GB and the minimum purchase. Pricing pages are small, so estimate your total MB first.
- Countries and cities covered, and whether you can pick them.
- Rotating versus sticky sessions.
- How the IPs are sourced and whether the owners consented.
- The acceptable-use policy: does it allow your use?
- Success rate, speed, support and any free trial.

**What to verify in your own pipeline**
- The exit country: call an IP-info service through the same proxy and compare it with the country you asked for. Reject mismatches.
- Currency, tax display and language changes. A price difference may come from these, not from different pricing.
- Time of day and A/B tests. Repeat measurements and compare at similar times.
- Cookies and personalization. Use a clean session each time.
- A written record for every data point: URL, country, exit country, timestamp.

**Boundaries**
- Comparing prices on public pages is a legitimate research use, but a site's terms may still restrict automated access. Check them first, and prefer sites that permit it or offer an official API or dataset.
- Do not use proxies to bypass blocks, logins, paywalls or CAPTCHAs. If a site blocks you, record it and move on.
- Keep volume low, rate-limit yourself and identify your project in the User-Agent.

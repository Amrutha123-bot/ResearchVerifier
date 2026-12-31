# Research Verifier

A polished, production-quality frontend for an AI-powered claim verification application.
Built with React, TypeScript, Vite and Tailwind CSS. Frontend only — it talks to your existing
Python FastAPI backend; no database, auth or backend code is included.

## Features

- **Dashboard** — welcome section, quick stats, recent verification activity and live system status.
- **Submit Claim** — large claim input, web/academic source selection, validation and loading states.
- **Verification Result** — verdict banner (Supported / Refuted / Not Enough Information),
  explanation, evidence cards with title, URL, snippet and source type, contradiction details,
  and feedback submission.
- **History** — recent submissions with claim and verdict status. Because the backend does not
  expose a history-list endpoint, submissions are recorded in browser local storage; server-fetched
  updates are clearly labelled as such.
- **Document Upload** — PDF upload with progress and ingestion status. The UI explicitly explains
  that document ingestion and claim verification are separate steps.

## Getting started

1. Install dependencies:

   ```bash
   npm install
   ```

2. Configure the API base URL. Copy the example env file and point it at your FastAPI service:

   ```bash
   cp .env.example .env
   # then edit .env:
   VITE_API_BASE_URL=http://localhost:8000
   ```

   The backend must expose its OpenAPI schema at `/docs` (standard for FastAPI). Request and
   response shapes used by this frontend follow that schema.

3. Start the dev server:

   ```bash
   npm run dev
   ```

## Scripts

| Command | Purpose |
| --- | --- |
| `npm run dev` | Start the Vite dev server |
| `npm run build` | Production build |
| `npm run preview` | Preview the production build |
| `npm run typecheck` | TypeScript check |
| `npm run lint` | ESLint |

## Backend endpoints used

- `POST /submissions` — create a submission
- `POST /submissions/{submission_id}/claims` — add a claim
- `POST /submissions/{submission_id}/verify` — start verification
- `GET /submissions/{submission_id}` — fetch a submission
- `GET /claims/{claim_id}` — fetch a claim (polled until verification completes)
- `POST /documents/` — upload a PDF document
- `POST /verdicts/{verdict_id}/feedback` — submit verdict feedback
- `GET /health` — service health check

## Architecture notes

- All API communication lives in `src/services/` (`api.ts` for requests, `types.ts` for shared
  types, `history.ts` for local history, `hooks.ts` for shared loading/error state).
- No API keys or secrets are embedded in the frontend; the only configuration is the public
  `VITE_API_BASE_URL`.
- Polling: the result page polls `GET /claims/{claim_id}` every 4 seconds until the claim reaches
  a terminal status.

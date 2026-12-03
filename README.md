# LKY persona chatbot · prompt-only baseline

Issue [#2](https://github.com/vincentoei/lky-chatbot/issues/2) proves streamed generation through Next.js → FastAPI → OpenRouter. This is an interpretation of Lee Kuan Yew's voice, with no historical evidence, retrieval, quotations, or source citations. Each question is independent. Retrieval and current-chat follow-ups belong to later milestones.

## Local setup

Use Node.js 22, Python 3.12, and [uv](https://docs.astral.sh/uv/). Dependency versions are locked.

```bash
uv sync --project backend --frozen
npm ci --prefix frontend
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
```

Set the variables below in those ignored files. Leave `DEMO_ENABLED=false` until a capped provider key and controlled access are configured. Start the servers in separate terminals:

```bash
uv run --directory backend --env-file .env uvicorn app:app --reload
npm --prefix frontend run dev
```

Open `http://localhost:3000` and authenticate as `demo` using `DEMO_PASSWORD`. The browser calls `/api/chat` on the frontend; that server route forwards to the separate API with a server-only token. No browser CORS configuration or public API URL is needed.

| Variable | Location | Purpose |
| --- | --- | --- |
| `OPENROUTER_API_KEY` | Backend only | Provider credential; use a dedicated key with a non-resetting credit cap |
| `OPENROUTER_MODEL` | Backend only | Generator, default `openai/gpt-4.1-mini` |
| `API_ACCESS_TOKEN` | Both servers | Matching random server-to-server credential |
| `API_PROTECTION_BYPASS` | Frontend server only, optional | Temporary Vercel automation authentication for a protected API preview; leave empty for normal production |
| `DEMO_ENABLED` | Backend only | Explicit `true` enables generation; missing/other values pause it |
| `API_BASE_URL` | Frontend server only | API origin, e.g. local port 8000 |
| `DEMO_PASSWORD` | Frontend server only | Password for the fixed Basic-auth username `demo`; missing configuration fails closed |
| `SMOKE_BASE_URL` | Smoke runner only | Existing frontend URL; setting this prevents local fixture servers from starting |
| `SMOKE_DEMO_PASSWORD` | Smoke runner only | Password for the existing frontend |
| `SMOKE_MOBILE` | Smoke runner only | Any nonempty value selects a 390 × 844 viewport |
| `SMOKE_BROWSER_CHANNEL` | Smoke runner only, optional | CI selects preinstalled `chrome`; unset locally to use Playwright’s bundled Chromium |

None of these variables uses `NEXT_PUBLIC_`. Do not commit `.env`, `.env.local`, or `.vercel` files. The root `.env` may hold local credentials; pass an explicit `--env-file` path when using it. The application does not persist chat history or log question/answer content; requests are sent to OpenRouter and its provider under their data policies.

## Checks

```bash
uv run --directory backend python -m pytest
uv run --directory backend mypy app.py ../scripts/check_cold_chat.py
npm --prefix frontend run typecheck
npm --prefix frontend run build
npx --prefix frontend playwright install chromium
npm --prefix frontend run smoke
SMOKE_MOBILE=1 npm --prefix frontend run smoke
```

API tests replace only the external provider HTTP transport. Browser checks launch the production Next.js server and a real FastAPI socket server with a delayed provider fixture; no OpenRouter credit is consumed. Build before browser tests. Local smoke servers use dedicated ports 3122 and 8122 to avoid ordinary development servers. CI runs these checks without provider credentials on PRs and main, adds mobile smoke coverage, and retains separate desktop/mobile artifacts for seven days. The build uses the supported webpack builder because this development environment blocks Turbopack worker ports.

To check a real deployment, set `SMOKE_BASE_URL` and `SMOKE_DEMO_PASSWORD` securely, then run `npm --prefix frontend run smoke`. One short paid generation runs; local provider-failure and Stop fixtures are skipped. The same command with `SMOKE_MOBILE=1` costs another generation. Never point deployment smoke tests at unrestricted reviewer traffic.

## API and limits

`POST /chat`, bearer-authenticated, accepts only `{"question":"..."}`. Unknown fields, blank questions, non-string values, and questions over 2,000 characters receive 422. The raw request body is limited to 12,000 bytes before JSON parsing, including chunked bodies; oversized bodies receive 413. Missing/wrong or malformed API access returns 401. The frontend proxy rejects cross-origin requests with 403 and non-JSON requests with 415 before forwarding. Disabled or unconfigured generation returns 503. `/health` returns process readiness, configured generator, and deployment environment without calling the provider. It does not claim provider readiness.

Successful HTTP responses stream newline-delimited UTF-8 JSON (`application/x-ndjson`):

```json
{"type":"delta","text":"An interpretation: "}
{"type":"delta","text":"build resilient institutions."}
{"type":"done","finish_reason":"stop"}
```

A provider failure yields `{"type":"error","message":"The answer could not finish. Please try again."}` instead of `done`. EOF alone is never success. Completion requires provider finish reason `stop` or `length` plus `[DONE]` and some text. A `length` finish is visibly marked as reaching the output limit. Partial content remains visible with an Incomplete state after a failure or Stop.

Output is capped at 512 provider tokens and 8,000 received characters. There are at most two provider attempts, with one 250 ms delay for transient HTTP/connection failures before any text. Partial answers are never retried. Provider fallback routing is disabled. Each provider operation has a 15 s HTTP timeout and generation has a 40 s overall deadline; the frontend proxy/browser allow 50/55 s respectively. Client cancellation closes the stream. Provider bodies and credentials are excluded from public errors.

## Two-project Vercel deployment

Create two projects connected to this Git repository:

| Project | Root Directory | Framework | Build |
| --- | --- | --- | --- |
| `lky-chatbot-api` | `backend` | FastAPI | Auto-detect `app.py` and `pyproject.toml` |
| `lky-chatbot-web` | `frontend` | Next.js | `npm run build`, Node.js 22 |

Each directory has its own `vercel.json`. Both functions allow 60 s. Keep the production branch `main`. Put backend variables on the API project and frontend variables on the web project, using identical `API_ACCESS_TOKEN` values. Deploy the API first, then set `API_BASE_URL` to its HTTPS production alias and deploy the frontend. Use Vercel's sensitive environment-variable storage; send values via stdin rather than CLI arguments. Changing the disable switch in Vercel requires redeploying the API. CLI monorepo deployments should upload from the repository root, with the correct linked project/`VERCEL_PROJECT_ID`, so Root Directory is applied once.

The frontend Basic-auth gate and backend bearer token restrict this milestone to controlled testing. This milestone has no shared rate limiter and must not be advertised for unrestricted use. A process-local counter would not protect serverless spending. Verify shared/platform rate limiting and demo controls in the later final-demo ticket before inviting reviewers.

Budget: $10 total, including $4 reserved for reviewers. The current conservative allocation is $0.10 for historical testing, a $2.50 dedicated development cap, $0.50 for embeddings, and at most $2.90 for evaluation. Prefer a dedicated development key capped at $2.50 without resets; inspect `/api/v1/key` before and after paid runs. The initial run used a shared $10 key; the follow-up switched this chatbot to a dedicated $2.50 non-resetting development key. Keep a conservative $0.10 historical-testing allowance, $0.50 for embeddings, and at most $2.90 for evaluation, leaving $4 for reviewers within the $10 project budget. These caps do not ring-fence account cash from unrelated projects. See the [budget and cold-chat follow-up](docs/evidence/issue-2-followup.md) for verified settings and reproduction. See [issue #2 evidence](docs/evidence/issue-2.md) for measured usage and remaining verification limits.

Provider/deployment references: [Vercel FastAPI deployment](https://vercel.com/docs/frameworks/backend/fastapi), [OpenRouter streaming](https://openrouter.ai/docs/api/reference/streaming), [OpenRouter credit limits](https://openrouter.ai/docs/api/reference/limits).

The API root and favicon probes use static CDN responses to avoid waking Python for deployment metadata. `/health` checks the running process. The reproducible cold-chat verifier in [the follow-up record](docs/evidence/issue-2-followup.md) requires platform-confirmed cold invocation metadata; warm-only success does not pass.

Cold-start acceptance passed through the deployed frontend against a protected preview of the same API project: 900 ms cold initialization and explicit streamed completion. Normal production routing was restored and temporary test access revoked. See [the acceptance and CI record](docs/evidence/issue-2-cold-acceptance.md).

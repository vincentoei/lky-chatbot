# LKY persona chatbot · historical evidence

The Next.js → FastAPI → OpenRouter chatbot uses dense retrieval over **272 sources / 302 passages**: 267 NAS historical texts (1959–2011) and five CC0 U.S. diplomatic records (1967–1978). The NAS texts include speeches/interviews and explicitly labelled messages, comments, a film script and a speech précis. The corpus contains selected reviewed excerpts, not full source transcripts. NAS use proceeds on the owner’s confirmation of permission, including additional sources; written terms were not independently inspected.

Answers use an LKY persona interpretation, cite historical claims, label extrapolations and acknowledge evidence limits. Memoir excerpts and periodical articles remain absent. The owner accepts the current corpus as sufficient; expansion to 1,000+ is optional future work. Of the 170 HTML files supplied through the owner’s browser session, 139 were admitted after passage review. Dense, BM25 and hybrid retrieval are selectable on the server. [Issue #8's evaluation](docs/evidence/issue-8/acceptance.md) selects dense from development results, freezes configuration before held-out testing, and discloses remaining support failures. [Human review and endorsement](docs/evidence/issue-8/human-review/acceptance.md) is recorded, preserving agent authorship and the reported diagnostic failures. Current-chat follow-ups are implemented. [Reviewer delivery evidence](docs/evidence/issue-9/acceptance.md) records the release checks. [Submission and technical notes](docs/submission.md) describe the final implementation, results and limits.

[The follow-up correction](docs/evidence/issue-8/postfix.md) preserves dated source context and checks actual account credit plus spending across the known project keys before evaluation calls. [Human-review instructions and packets](docs/evidence/issue-8/human-review/README.md) document the completed human endorsement and its review procedure.

Demo: [lky-chatbot-web.vercel.app](https://lky-chatbot-web.vercel.app). Public reviewer mode is explicitly enabled only after platform rate limiting. Availability is bounded by the owner-controlled provider allowance.

Try: “What economic priorities did Lee emphasize to Carter in October 1977?” Inspect the inline citation to read the supporting passage and its context. See [source permissions and index reproduction](backend/corpus/README.md) and [issue #4 current acceptance evidence](docs/evidence/issue-4-nas/pre-pr.md). The real index is committed at `backend/data/index.json`; serving does not require rebuilding it or downloading source material.

## Local setup

Use Node.js 22, Python 3.12, and [uv](https://docs.astral.sh/uv/). Dependency versions are locked.

```bash
uv sync --project backend --frozen
npm ci --prefix frontend
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
```

Set the variables below in those ignored files. Leave `DEMO_ENABLED=false` until credentials and access controls are configured. Local development uses Basic auth by default. Start the servers in separate terminals:

```bash
uv run --directory backend --env-file .env uvicorn app:app --reload
npm --prefix frontend run dev
```

Open `http://localhost:3000` and authenticate as `demo` using `DEMO_PASSWORD`. The browser calls `/api/chat` on the frontend; that server route forwards to the separate API with a server-only token. No browser CORS configuration or public API URL is needed.

| Variable | Location | Purpose |
| --- | --- | --- |
| `OPENROUTER_API_KEY` | Backend only | Provider credential; use a dedicated key with a non-resetting credit cap |
| `OPENROUTER_MODEL` | Backend only | Generator, default `openai/gpt-5.4`; use a model compatible with low reasoning |
| `EMBEDDING_MODEL` | Backend only | Query model, must match index; default `openai/text-embedding-3-small` |
| `EMBEDDING_DIMENSIONS` | Backend only | Query dimensions, must match index; default `1536` |
| `INDEX_PATH` | Backend only, optional | Read-only artifact; defaults to `data/index.json` beside `app.py` |
| `RETRIEVAL_MODE` | Backend/evaluation | `dense` (default), `bm25`, or `hybrid`; restart the API after changes |
| `RETRIEVAL_CANDIDATES` | Backend/evaluation | Per-retriever candidate limit, default `20` (range 1–100) |
| `RETRIEVAL_RRF_CONSTANT` | Backend/evaluation | Equal-weight RRF rank constant, default `60` (range 1–1,000) |
| `RETRIEVAL_CONTEXT_PASSAGES` | Backend/evaluation | Maximum selected passages, default `5` (range 1–20) |
| `RETRIEVAL_CONTEXT_TOKENS` | Backend/evaluation | Approximate evidence JSON budget, default `4000` (range 100–16,000) |
| `RETRIEVAL_OVERLAP_THRESHOLD` | Backend/evaluation | Five-word shingle overlap divided by the smaller set; default `0.8` (range greater than 0 through 1) |
| `API_ACCESS_TOKEN` | Both servers | Matching random server-to-server credential |
| `API_PROTECTION_BYPASS` | Frontend server only, optional | Temporary Vercel automation authentication for a protected API preview; leave empty for normal production |
| `DEMO_ENABLED` | Backend only | Explicit `true` enables generation; missing/other values pause it |
| `API_BASE_URL` | Frontend server only | API origin, e.g. local port 8000 |
| `DEMO_PASSWORD` | Frontend server only | Password for username `demo` when public mode is off; missing configuration fails closed |
| `PUBLIC_DEMO_ENABLED` | Frontend server only | Exact `true` permits signed-out reviewer access; default gated. Enable after configuring the platform firewall |
| `SMOKE_PUBLIC` | Smoke runner only | Run without Basic auth and enable public mode on local fixture server |
| `SMOKE_BASE_URL` | Smoke runner only | Existing frontend URL; setting this prevents local fixture servers from starting |
| `SMOKE_DEMO_PASSWORD` | Smoke runner only | Password for the existing frontend |
| `SMOKE_MOBILE` | Smoke runner only | Any nonempty value selects a 390 × 844 viewport |
| `SMOKE_BROWSER_CHANNEL` | Smoke runner only, optional | CI selects preinstalled `chrome`; unset locally to use Playwright’s bundled Chromium |
| `SMOKE_PROTECTION_BYPASS` | Verification runner only, optional | Header credential for a protected frontend preview |

None of these variables uses `NEXT_PUBLIC_`. Do not commit `.env`, `.env.local`, or `.vercel` files. The root `.env` may hold local credentials; pass an explicit `--env-file` path when using it. The application does not persist chat history or log question/answer content; requests are sent to OpenRouter and its provider under their data policies.

## Checks

```bash
uv run --directory backend python -m pytest
uv run --directory backend mypy app.py conversation.py corpus.py retrieval.py evaluate_retrieval.py evaluation_cases.py evaluate_answers.py review_answers.py prepare.py acquire_frus.py acquire_topics.py catalogue_nas.py stage_nas.py acquire_nas.py import_nas_html.py benchmark_corpus.py check_boundaries.py ../scripts/check_cold_chat.py ../scripts/check_temporal_grounding.py
npm --prefix frontend run typecheck
npm --prefix frontend run build
npx --prefix frontend playwright install chromium
npm --prefix frontend run smoke
SMOKE_PUBLIC=1 npm --prefix frontend run smoke
SMOKE_MOBILE=1 npm --prefix frontend run smoke
```

API tests use a fixed explicitly synthetic corpus, replace only external embedding/generation HTTP calls, and exercise real cosine ranking and citation mapping. Offline checks inspect preparation artifacts/cache and reject restricted, unreviewed, unattributed or changed input before provider work. Browser checks launch production Next.js and a real FastAPI socket server with delayed provider fixtures and the actual index; query semantics are stubbed for UI checks. No OpenRouter credit is consumed. Build before browser tests. Local servers use ports 3122 and 8122. CI runs these checks without credentials on PRs and main, adds mobile coverage, and retains desktop/mobile artifacts for seven days. The build uses webpack because this development environment blocks Turbopack worker ports.

## Retrieval comparisons and local diagnostics

The committed index supplies both the vectors and the lexical corpus: BM25 is built in memory once at startup from exactly the same passage texts/identities. No new index format, document downloads or document embeddings are required. Lexical matching uses case-folded Unicode word tokens without stemming or stop-word removal, BM25 `k1=1.5`, `b=0.75`, and positive smoothed IDF. BM25 excludes zero-match candidates and skips query embedding calls. Dense and hybrid each make one query-embedding call. Hybrid merges by passage ID using equal-weight reciprocal rank fusion, one-based ranks and constant 60; raw BM25/cosine magnitudes do not determine the fusion. No ranking score is an evidence-confidence estimate or relevance threshold.

Each mode removes heavily overlapping text before selecting up to five whole passages within an approximate 4,000-token evidence budget. The estimate is serialized evidence JSON characters divided by four, rounded up, including metadata; it is not a model-tokenizer guarantee. The budget applies to retrieved evidence, with the existing question, system prompt and output limits separate. An oversized passage is skipped rather than cut away from its qualifications. Fewer than four passages is expected for sparse lexical matches, duplicates or limited budget. The selected dense configuration keeps these evaluated settings; `/health` reports the actual loaded configuration. Invalid configuration fails readiness before provider calls.

Reproduce the same 23 existing development questions against all modes, using the committed index, known-source labels and cached real query embeddings (no credentials or paid calls):

```bash
uv run --no-env-file --directory backend python evaluate_retrieval.py \
  --cases ../docs/evidence/issue-4-nas/batch-003-retrieval-cases.json \
  --query-vectors ../docs/evidence/issue-5/query-vectors.json \
  --output /tmp/retrieval-comparison.json
```

Use `--modes dense` for dense alone, or `--modes bm25 hybrid` for a subset. The command applies the same environment settings and context selection as the chat API, overriding only mode for each comparison. The cached query file records model/dimensions and exact question order; changed questions require compatible new vectors. The report identifies the index and input hashes, selected passages, candidate identities/ranks, ranking scores, misses and local warm timings. The original labels use known-source hit/MRR at five; optional `relevant_passage_ids` require the exact supporting passage and produce passage hit/MRR instead. Do not mix relevance units. It deliberately records evaluation questions in the output. Neither label convention establishes exhaustive recall or answer support. The [issue #5 evidence record](docs/evidence/issue-5/acceptance.md) is historical; the [issue #8 record](docs/evidence/issue-8/acceptance.md) contains the 30-case experiment, actual failures, frozen selection, reproduction commands and pending human-review worksheets.

For local inspection of the full chat path, explicitly install a diagnostics callback while starting a loopback server:

```bash
uv run --directory backend --env-file .env python - <<'PY'
import json
import uvicorn
from app import create_app

local_app = create_app(diagnostics_sink=lambda trace: print(json.dumps(trace), flush=True))
uvicorn.run(local_app, host="127.0.0.1", port=8000)
PY
```

This opt-in prints original/resolved query, mode/configuration, index hash, candidates/ranks, selected/skipped passages and embedding/retrieval timings before generation. The local resolution trace includes the original question, retrieval question, retained turn count and resolution timing. Treat this console output as local chat data. The default deployed `app` installs no callback, persists no diagnostics, and returns no trace/query text or ranking scores in the stream. Source citations keep their existing metadata/identity contract in all modes.

For a bounded group of issue #4 opt-in development examples (seven HTML cases, separate from CI):

```bash
uv run --directory backend --env-file ../.env python check_boundaries.py --html-only \
  --output /tmp/issue-4-html-development.json
```

The runner exercises the local API with actual embeddings/generation, records `/health` configuration and stream events, and checks observed usage before/after calls. It stops further calls at an observed $0.25 increment; provider accounting can lag, so this is not a hard spending cap. Use a provider-capped development key. The evidence-injection case modifies only a temporary artifact and labels that mutation in the report. Inspect the expected facts and every generated claim/citation manually; fixtures and completed streams do not establish historical accuracy. The prompt is versioned as `evidence-boundaries-v3`, exposed by `/health`; retrieval and output settings remain unchanged.

To check a real deployment, set `SMOKE_BASE_URL` and `SMOKE_DEMO_PASSWORD` securely, then run `npm --prefix frontend run smoke`. One short paid generation runs; local provider-failure and Stop fixtures are skipped. The same command with `SMOKE_MOBILE=1` costs another generation. Never point deployment smoke tests at unrestricted reviewer traffic.

For the observed temporal-grounding regression, run the opt-in real-model check against a configured frontend (four questions, twice each):

```bash
uv run --directory backend --env-file ../.env python ../scripts/check_temporal_grounding.py \
  --frontend <configured-preview-url> --repeat 2 \
  --expected-index ff4ec906b580f52266ba9c5dc43a8e6bcf9e7223978745f842f19d3101b9c269 \
  --output ../docs/evidence/issue-3-temporal-after.json
```

Provide `SMOKE_PROTECTION_BYPASS` securely when Vercel protects the frontend. Review every saved answer against document 285 section 1: holding until April 1971, conditional on the pound, does not establish complete withdrawal by that date. The command checks completion, source mapping, the artifact hash, and the observed bad wording; it explicitly requires a separate semantic-support review. It makes paid calls and is not run by normal CI. `--replay <captured-report.json>` checks saved responses without provider calls.

The initial `gpt-4.1-mini` generator repeated the unsupported deadline even after stronger instructions and temperature zero. A GPT-4.1 comparison removed that error but still invented a start/order for the withdrawal process. The corrected configuration uses `openai/gpt-5.4` with low reasoning, reasoning excluded from returned content, no temperature parameter, and a 1,024-token combined reasoning/output cap. Embeddings remain `openai/text-embedding-3-small`. The regression command also accepts `--api <FastAPI-origin>` with `API_ACCESS_TOKEN` for isolated generator comparisons. This is a narrow development regression, not a held-out quality evaluation or a guarantee that all answers are supported. Existing deployed `OPENROUTER_MODEL` values override the new default; use the corrected generator when releasing this branch.

## Current-chat follow-ups

The initial chat offers editable starting questions. Completed answers without
inspectable cited passages say so explicitly. Source citations open keyboard-accessible
evidence panels with provenance and original-source links. Failed or stopped requests
keep their partial answer visibly incomplete and leave the question available to
edit and send again; duplicate in-flight submissions are blocked. Public failures
use fixed guidance rather than backend/provider exception text. See the
[issue #7 acceptance evidence](docs/evidence/issue-7/acceptance.md) for desktop/mobile
screenshots, recovery checks and verification limits.

The browser keeps completed exchanges in memory only. Refresh starts a new chat;
there is no local/session storage or server-side conversation store. Earlier answers
remain expandable with their own evidence. Failed/stopped answers are excluded from
future context. Up to six recent exchanges are sent with each question. The API
reapplies the limit even for direct callers (at most 24 input exchanges, 2,000
characters per prior question, 8,000 per prior answer).

History has a conservative 6,000-token budget: count serialized UTF-8 bytes, including
JSON framing, as one token each. This deliberately overestimates normal English
byte-token model usage, rather than relying on a characters/4 approximation. Keep a
contiguous recent suffix; if the newest exchange alone is too large, shorten its
answer with an explicit `[truncated]` marker. Never shorten a prior question; if it
cannot fit with any answer, omit that exchange. The original current question is
always preserved, with its existing 2,000-character limit. History, retrieved
evidence, system instructions and output have separate budgets.

An English reference heuristic gates `RESOLVER_MODEL` (default
`openai/gpt-4.1-mini`). Pronoun/reference follow-ups such as “Would that work in
Indonesia?” receive one non-streaming resolution call, at most 256 output tokens,
a six-second total deadline, no retries and no provider fallback. Self-contained
questions bypass it; explicit “New topic:” also bypasses it. This heuristic can miss
implicit references or call the resolver unnecessarily for some pronouns; it is not
a general language-understanding guarantee. The resolver is instructed to return
self-contained questions unchanged and avoid inventing a topic when ambiguous.
Failure produces a 503 before embedding or generation; retry or explicitly name the
topic. No unresolved fallback silently inherits the preceding retrieval query.

Dense, BM25 and hybrid retrieval all use the resolved query. Generation still gets
the original question and bounded recent chat, marked as untrusted context rather
than historical evidence. Only newly retrieved evidence supplies citation identities.
The default deployed app saves no chat diagnostics; an opt-in local diagnostics sink
can capture the query resolution. See [issue #6 acceptance evidence](docs/evidence/issue-6/acceptance.md).

## API and limits

`POST /chat`, bearer-authenticated, accepts `{"question":"...", "history":[{"question":"...", "answer":"..."}]}`; history is optional. Unknown fields, blank questions, non-string values, and questions over 2,000 characters receive 422. The raw body is limited to 48,000 bytes before JSON parsing; oversized bodies receive 413. Missing/wrong or malformed API access returns 401. The frontend rejects cross-origin requests with 403 and non-JSON requests with 415. Disabled/unconfigured generation, missing/incompatible indexes and failed query embeddings return 503. `/health` reports process/index readiness, artifact hash/size/count/model/dimensions, generator and environment without provider calls. It returns 503 when the index cannot load; it does not claim provider readiness.

Successful HTTP responses stream newline-delimited UTF-8 JSON (`application/x-ndjson`):

```json
{"type":"delta","text":"An interpretation: "}
{"type":"delta","text":"the recorded concern was internal insurgency [E1]."}
{"type":"sources","sources":[{"citation_id":"E1","passage_id":"...","title":"...","url":"https://...","text":"..."}],"unknown_citations":[]}
{"type":"done","finish_reason":"stop"}
```

A provider failure yields `{"type":"error","message":"The answer could not finish. Please try again."}` instead of `done`. EOF alone is never success. Completion requires provider finish reason `stop` or `length` plus `[DONE]` and some text. A `length` finish is visibly marked as reaching the output limit. Partial content remains visible with an Incomplete state after a failure or Stop.

The `sources` event is sent just before `done` when the answer contains `[E<number>]` markers; it includes only cited IDs that resolve to the retrieved passages. Unknown IDs are listed without source metadata and stay unlinked. The example omits most metadata for brevity; actual entries include event/publication dates, locators, speaker/context and permission status. The frontend renders answer text as text, never model-authored HTML/Markdown links. `X-Evidence-Index-SHA256` on the actual response identifies the loaded artifact through the frontend proxy.

Output is capped at 1,024 combined provider reasoning/output tokens and 8,000 received answer characters. The generator uses low reasoning; reasoning content is excluded from the response and never rendered. Dense/hybrid questions make one query-embedding request (15 s HTTP timeout); BM25 skips embedding. Each accepted question then makes at most two generation attempts, with a single 250 ms retry delay before any text. Partial answers are never retried. Fallback routing is disabled. Generation has a 40 s overall deadline; the frontend/browser allow 50/55 s for the combined path, so resolution or a slow embedding can reduce the remaining generation time. Client cancellation closes the stream. Provider bodies and credentials are excluded from public errors.

## Two-project Vercel deployment

Create two projects connected to this Git repository:

| Project | Root Directory | Framework | Build |
| --- | --- | --- | --- |
| `lky-chatbot-api` | `backend` | FastAPI | Auto-detect `app.py` and `pyproject.toml` |
| `lky-chatbot-web` | `frontend` | Next.js | `npm run build`, Node.js 22 |

Each directory has its own `vercel.json`. Both functions allow 60 s. Keep the production branch `main`. Put backend variables on the API project and frontend variables on the web project, using identical `API_ACCESS_TOKEN` values. Deploy the API first, then set `API_BASE_URL` to its HTTPS production alias and deploy the frontend. Use Vercel's sensitive environment-variable storage; send values via stdin rather than CLI arguments. Changing the disable switch in Vercel requires redeploying the API. CLI monorepo deployments should upload from the repository root, with the correct linked project/`VERCEL_PROJECT_ID`, so Root Directory is applied once.

Public reviewer mode uses `PUBLIC_DEMO_ENABLED=true` on the frontend while the API still requires a server-only bearer token. Apply the [frontend firewall configuration](docs/deployment/web-firewall.json) before opening public access. Vercel enforces six chat POSTs per IP per minute per region across frontend instances; a 429 is shown with retry guidance. Regional/IP counters are not a global spending cap. The existing non-resetting OpenRouter key cap remains the provider control. The owner waived the original $10/$4 delivery gates in issue #9; see the [operations guide](docs/deployment/operations.md) for actual scope, pause/recovery and accounting.

GitHub PR previews require their own branch-scoped **Preview** secrets; Production variables do not configure them. For `feat/issue-3-dense-evidence`, the API has its provider/model, enable switch, embedding configuration and a separate preview access token. The frontend has the matching token, demo password, stable API branch URL and server-only protection-bypass credential. The stable API branch URL follows subsequent backend deployments. Variable changes apply to new deployments, so rebuild both previews after configuring them. Keep the Vercel protection gate enabled and scope these variables to this branch.

The original plan allocated $10 total, including $4 for reviewers. For issue #9 the owner explicitly waived those cost/reserve gates to prioritize completing the project; no claim that the original financial criteria were met is made. Existing bounded requests/output/retries and the provider cap remain. Refresh the observation without paid generation:

```bash
uv run --directory backend --env-file ../.env python ../scripts/report_usage.py \
  --output /tmp/usage.json
```

The report includes current-key usage and the $1.97 conservative prior-key/historical allowance once. It distinguishes account cash from project usage, and does not reconstruct historical cost categories.

`check_boundaries.py` defaults to `--budget-scope project`: it requires at least $4.25 remaining before a question, retaining the $4 reviewer reserve plus a $0.25 run allowance. For a separate development key capped at **at most $2.50 without resets**, add `--budget-scope development` to the documented commands. That mode requires at least $0.25 remaining and records that the reviewer reserve is held outside this key; use it only when the overall project ledger keeps that $4 available separately. A larger or uncapped key is rejected in development mode. Neither mode changes provider key limits or increases the project budget. Reconcile usage across all project keys against the allocations before paid work; key caps do not reserve account cash against unrelated spending. The runner checks observed remaining allowance before each question and stops at $0.25 observed incremental usage. Provider accounting can lag and an in-flight question can exceed that observed ceiling, so it is not a guaranteed billing cap.

Provider/deployment references: [Vercel FastAPI deployment](https://vercel.com/docs/frameworks/backend/fastapi), [OpenRouter streaming](https://openrouter.ai/docs/api/reference/streaming), [OpenRouter credit limits](https://openrouter.ai/docs/api/reference/limits).

The API root and favicon probes use static CDN responses to avoid waking Python for deployment metadata. `/health` checks the running process. The reproducible cold-chat verifier in [the follow-up record](docs/evidence/issue-2-followup.md) requires platform-confirmed cold invocation metadata; warm-only success does not pass.

The following issue #2/#3 records are historical; [issue #9](docs/evidence/issue-9/acceptance.md) identifies the final artifacts and deployment.

Historical issue #2 baseline cold-start acceptance is recorded in [the acceptance and CI record](docs/evidence/issue-2-cold-acceptance.md). Issue #3 verifies the actual initial index through protected frontend/API previews, with 772 ms cold initialization and explicit streaming completion; see [current acceptance evidence](docs/evidence/issue-3.md). Production routing remains on main until this branch is released.

The [issue #3 PR-fix record](docs/evidence/issue-3-fixes.md) supersedes the original broad answer-support verdict. It records the final GPT-5.4 configuration, targeted source review, repaired automatic previews, and a fresh 989 ms cold start with 195 MB peak memory. Production model overrides must select the corrected generator when this branch is released.

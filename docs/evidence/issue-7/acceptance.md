# Issue #7 acceptance evidence

Ticket: [Make chat and evidence usable on mobile and during failures](https://github.com/vincentoei/lky-chatbot/issues/7).

Started from updated `main`, `fd1cfff004cdd9e3c1d1207f847bddd2ab792596`, on
`feat/issue-7-chat-usability`. Verification date: 4 December 2026.
Existing untracked glossary, ADR, build-plan and NAS metadata files were left alone;
the local assessment file was not staged.

## Acceptance criteria

| Criterion | Implementation and observed evidence |
| --- | --- |
| Useful suggested questions, interpretation notice, readable typography, desktop/mobile layout | Three starting questions cover a historical question, education and a modern extrapolation. Selecting one fills and focuses the editable input without generating a request. The interpretation notice remains above the form. Suggestions live in the empty state so the mobile form stays near the top. The browser checks verify selection and the notice; completed-answer checks assert no horizontal overflow. Visually inspected [desktop initial state](desktop-initial.png), [mobile initial state](mobile-initial.png), and the expanded evidence screenshots below. |
| Semantic, labeled, keyboard-operable evidence with permitted text, provenance and source links; no visitor diagnostics | Citation buttons open native `details` and focus their `summary`. The browser check focuses the citation, presses Enter, verifies focus moved, closes with Space, and reopens with Enter. It checks the actual index passage text, event/publication dates, passage-level speaker attribution and original FRUS URL. Only well-formed HTTPS metadata with boolean `display: true` is rendered. A malformed-wire fixture includes a string permission, withheld passage, malformed locator list, unsafe URL and null source; all are omitted. Model text is rendered as text, not HTML or model-authored links. Unknown `[E999]` is replaced with an unlinked unverified-reference label. Screenshots: [desktop evidence](desktop-evidence.png), [mobile evidence](mobile-evidence.png). |
| Loading/empty/completed states and visibly incomplete interrupted streams, excluded from later context | The existing initial, waiting, streaming, complete and incomplete wording is preserved; live status is outside the busy answer region. The delayed provider fixture verifies progressive text before completion. EOF without `done`, Stop, and stream error preserve partial text and show Incomplete. Follow-up requests after EOF, Stop and stream error have empty history in these fresh sessions. A bare empty `done` is now rejected rather than recorded as a completed exchange. Completion also requires a recognized finish reason. Screenshots: [desktop interruption](desktop-interrupted.png), [mobile interruption](mobile-interrupted.png). |
| Missing evidence, invalid citations, backend/provider failure, oversized input and existing limit responses; no secrets or internal exception details | Completed uncited answers explicitly say no inspectable passages were cited and no documented view is established. Unknown citations never create links. Only locally authored error messages reach visitors; a deliberately private stream-error message never appears in the page. HTTP 401, 413, 422, 429, 503 and 500 fixtures exercise safe proxy/browser guidance. The actual proxy/API reject 2,001-character questions with 422 and oversized request bodies with 413. The input caps entry at 2,000 and explains how to shorten it. The real API's provider-failure path is exercised with a provider HTTP 402 fixture. [Mobile provider failure](mobile-provider-error.png). |
| Recovery without duplicate in-flight requests; real frontend/API path and source rendering | A synchronous controller guard blocks three same-turn form submissions from producing more than one request. The check then stops that partial answer, sends a fresh question, verifies successful completion and verifies that no partial exchange was sent as history. Separate checks recover after provider failure, stream error, empty completion and EOF. All requests traverse the production Next.js proxy and a real FastAPI socket server. Normal source rendering uses actual retrieval against the committed index with only external provider calls stubbed. |
| Frontend type/build checks and focused desktop/mobile keyboard/error browser checks | Production build and TypeScript check passed. All 21 browser checks passed at 1280 × 900 and again at 390 × 844 in Chromium. The full backend suite passed: 95 tests. Strict backend mypy passed for all 16 configured files, and both offline exporter regression scripts passed. Reproduction commands below. |
| Browser-memory session behavior and scope | The existing multi-turn smoke check verifies six-turn context bounds, earlier evidence, new questions, and refresh clearing the chat. Failed exchanges remain excluded. Source inspection confirms React state/refs remain the only chat store; this ticket adds no accounts, persistence, uploads, live search, voice or animation. Backend production retrieval/generation behavior is unchanged. |

The browser checks live in [smoke.spec.ts](../../../frontend/tests/smoke.spec.ts).
The local fixtures are in [smoke_app.py](../../../backend/tests/smoke_app.py).
Normal questions use the actual FastAPI app, actual index and retrieval, and stubbed
external embeddings/generation. Special `Trigger ...` questions produce deliberately
broken wire data or HTTP failures from the **test server only**. They test consumer
failure handling, not production provider behavior or historical answer quality.
No OpenRouter credit was consumed.

## Checks and reproduction

Environment: Node 20.20.2, Python 3.12.13, Next.js 16.5.0, Playwright 1.65.2,
Chromium 159.0.8154.6. All commands ran against the implementation in this branch.

```bash
UV_CACHE_DIR=/tmp/lky-uv-cache uv run --no-env-file --directory backend python -m pytest
# 95 passed, 1 existing Starlette/httpx deprecation warning

UV_CACHE_DIR=/tmp/lky-uv-cache uv run --no-env-file --directory backend mypy \
  app.py conversation.py corpus.py retrieval.py evaluate_retrieval.py prepare.py \
  acquire_frus.py acquire_topics.py catalogue_nas.py stage_nas.py acquire_nas.py \
  import_nas_html.py benchmark_corpus.py check_boundaries.py \
  ../scripts/check_cold_chat.py ../scripts/check_temporal_grounding.py
# Success: no issues found in 16 source files

npm --prefix frontend run typecheck
npm --prefix frontend run build

PLAYWRIGHT_BROWSERS_PATH=/tmp/lky-issue7-browsers npx --prefix frontend playwright install chromium
PLAYWRIGHT_BROWSERS_PATH=/tmp/lky-issue7-browsers npm --prefix frontend run smoke
# 21 passed (34.8s), desktop
PLAYWRIGHT_BROWSERS_PATH=/tmp/lky-issue7-browsers SMOKE_MOBILE=1 npm --prefix frontend run smoke
# 21 passed (34.5s), mobile-sized viewport

PLAYWRIGHT_BROWSERS_PATH=/tmp/lky-issue7-browsers node scripts/check_nas_exporter.cjs
PLAYWRIGHT_BROWSERS_PATH=/tmp/lky-issue7-browsers node scripts/check_nas_html_exporter.cjs
git diff --check
```

The sandbox needed escalation for Git metadata writes, browser/server sockets,
Next.js build subprocesses and the async API tests. Browser binaries were installed
under `/tmp`. Initial runs blocked by those environment restrictions were rerun
successfully. Next.js logged `ECONNRESET`/`aborted` during deliberately cancelled or
rejected requests; these server messages were not rendered to visitors, the server
continued serving, and recovery checks passed.

## Verification limits

- No deployment or paid live-provider test was performed for this ticket. The
  complete local frontend/API path and source rendering were verified; current
  Vercel routing, production credentials, cold starts and real-provider availability
  remain unverified here. Existing deployment evidence is not a test of this branch.
- Mobile evidence uses a Chromium viewport, not a physical phone. Safari, Firefox,
  mobile software keyboards and screen-reader announcements were not tested.
  Keyboard controls, semantic markup and visible focus were checked in Chromium.
- HTTP 429 coverage proves the UI response to a limit, not shared rate limiting
  or a spending ceiling. Those backend/demo controls are outside this ticket.
- Deterministic fixture answers prove lifecycle and citation plumbing, not semantic
  support or persona quality. The source-rendering fixture intentionally includes
  an invalid citation to verify its handling.

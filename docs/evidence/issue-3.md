# Issue #3 acceptance evidence

Implemented on `feat/issue-3-dense-evidence`, starting from freshly fetched/fast-forwarded `main`, commit `0d5e608`. Scope: [issue #3](https://github.com/vincentoei/lky-chatbot/issues/3), “Answer a historical question with dense retrieval and visible evidence.” Existing untracked glossary/ADR/build-plan documents and local `challenge3.md` are excluded from the commit.

**Support-review correction:** a later live PR check found an unsupported April 1971 completion date despite correct retrieval and citation mapping. The original blanket answer-support verdict below is superseded by the captured [failure](issue-3-temporal-before.json) and targeted regression work. The original raw answers and cold measurements remain historical records; valid citation identities alone do not establish factual support.

**Resolved follow-up:** [PR review fixes](issue-3-fixes.md) records the corrected generator, eight independently reviewed deployed temporal cases, working automatic PR previews, fresh cold verification and desktop/mobile checks. The resolution is scoped to those targeted cases, not general answer accuracy.

## Acceptance criteria

| Criterion | Evidence and result |
| --- | --- |
| Timebox initial sourcing to two hours; establish real attributable English material and permitted ingestion/display | **Verified.** Official FRUS document 285 records Lee's conversation with Rusk, drafted by Galbraith. Official repository provides worldwide CC0 dedication. Branch timestamp 00:18:48 UTC, source downloaded 00:20:25, license retrieved 00:21:09, real index built 00:28 on 2026-12-04; sourcing stopped after the first usable seed, well inside two hours. [Source review](../../backend/corpus/README.md), [pinned license](../../backend/corpus/FRUS-LICENSE.md). This is explicitly reported diplomatic dialogue, not a verbatim Lee speech. |
| Record identity, title, URL, speaker/author, type, dates, locators, access/extraction/hash/review/use status; exclude restricted material | **Verified.** [Manifest](../../backend/corpus/manifest.json) contains every field, separately distinguishing event `1967-10-17` and volume publication `2001-08-08`. Extracted input SHA256 `58dde67b9c350b6037356890a9882ea7384c636801a7cb1a7dd2e147cb1f0f1d`. PMO/NAS text/artifacts excluded. Preparation rejects changed hashes, unreviewed material and missing ingestion/display/redistribution permission before any embedding. |
| Offline clean/deduplicate, preserve speaker/context, stable passages/metadata/cached embeddings; start around 400–600 tokens | **Verified.** [Acquisition](../../backend/acquire_frus.py) and [preparation](../../backend/prepare.py) commands reproduce four reviewed sections into two paragraphs-aware passages, approximately 459/470 tokens (characters/4 estimate). All four extracted sections matched the official HTML after the documented whitespace/footnote handling. Both passage contexts identify mixed reported dialogue and retain Rusk's replies and the drafter's judgments. Offline fixture proves cleaning, duplicate-locator retention, speaker boundary preservation, stable output and cache reuse. |
| Initially OpenRouter `openai/text-embedding-3-small`; model/dimensions recorded; incompatible configs rejected; unchanged work reused | **Verified.** Real committed artifact uses 1,536 dimensions. First build: `embedded=2,reused=0`; keyless unchanged rebuild: `embedded=0,reused=2`, identical hash/bytes. Cache identity includes text/model/dimensions and each completed batch is saved atomically. Startup model/dimension mismatch and query dimension mismatch checks pass. |
| FastAPI loads prebuilt index, actual dense cosine retrieval; no source downloading/embedding during serving | **Verified.** [Corpus runtime](../../backend/corpus.py) loads/validates once in lifespan, normalizes vectors and queries, and ranks exact dot products. Only the question is embedded at request time. Fixed-corpus API test uses unnormalized vectors to distinguish cosine from raw dot-product ranking, and asserts exactly one query-embedding operation followed by generation. Acquisition/preparation/cache are excluded from API deployment. |
| Real supported and paraphrased queries retrieve relevant evidence; server-owned citation IDs and expandable permitted passages with metadata/URLs | **Retrieval, citation mapping and UI verified; original answer-support verdict superseded.** [Raw original results](issue-3-real-queries.json), [direct screenshot](issue-3-live-direct.png), [paraphrase screenshot](issue-3-live-paraphrase.png). Both retrieved sections 1–2 with cosine 0.683127/0.589402, exposed the required metadata, and linked the readable original source. Later real checks found that Mini could turn “hold until April 1971” into unsupported completion “by April 1971.” See the [captured failure](issue-3-temporal-before.json) and retained [prompt-only](issue-3-temporal-prompt-only.json), [Mini at zero temperature](issue-3-temporal-mini-zero.json), and [GPT-4.1 comparison](issue-3-temporal-gpt41-local.json). |
| Unknown IDs never fabricated links; fixed-corpus API stubs providers while exercising real retrieval/mapping | **Verified.** API fixture resolves split-across-deltas `[E1]` to server metadata, reports `[E999]` without fabricated metadata, and leaves missing citations unlinked. Browser fixtures exercise the same mapping through real frontend/API servers. [Desktop](issue-3-fixture-desktop.png) and [mobile](issue-3-fixture-mobile.png) show known controls and inert unknown reference. Model-authored HTML/Markdown is displayed as text. |
| Deployed real index after cold start; inspect bundle/memory; record setup/reproduction | **Verified in protected previews.** [Correlated cold record](issue-3-cold-chat.json) has `verified_cold=true`, platform classification `cold`, initialization **772 ms**, peak **197 MB**, HTTP 200, progressive deltas and explicit `done`. Actual `/chat` header, forwarded by frontend, matches index SHA256 below. Vercel inspector reports **8.02 MB FastAPI bundle**, not merely source-upload size. Index is **72,275 bytes**, two vectors × 1,536. [Setup](../../README.md), [index reproduction](../../backend/corpus/README.md), and commands below. |

## Artifact and deployment

Index SHA256: `ff4ec906b580f52266ba9c5dc43a8e6bcf9e7223978745f842f19d3101b9c269`.

- API protected preview: `dpl_EUe5apLbKwqjoaac51BLWif26BS1`, https://lky-chatbot-k98ogu4gh-vincent-oeis-projects.vercel.app.
- Frontend protected preview: `dpl_c6pgLYNugMxLCaz2hKmUzEodrbUG`, https://lky-chatbot-7669w1zma-vincent-oeis-projects.vercel.app.
- Matching cold API request: `97fqz-1796344593727-f816edd9c37c`, 2026-12-04T00:36:33.727Z. First delta **4.905 s**, completion **6.025 s**, through both protected deployments and the frontend proxy.
- Vercel `inspect` reported the FastAPI function at **8.02 MB** in `iad1`; 60 s function limit and explicit `includeFiles: data/**`. Local index-load diagnostic: **7.79 ms**, **289,756 bytes** peak traced Python allocation, process max RSS **36,416 KiB**. Local timings/allocation are diagnostic and are not deployment latency/memory. Platform's 197 MB includes the full cold chat path.

This verifies a small real corpus in a protected preview, not production cold-start frequency, broad historical coverage or retrieval/answer quality across topics. Production routing stays on `main`. Reviewer access still uses the existing controlled password gate; this branch does not implement the separate unrestricted-demo/rate-limit work.

## Reproduction and validation

```bash
uv run --no-env-file --directory backend python acquire_frus.py
uv run --directory backend --env-file ../.env python prepare.py
uv run --no-env-file --directory backend python prepare.py
uv run --no-env-file --directory backend python -m pytest
uv run --no-env-file --directory backend mypy app.py corpus.py prepare.py acquire_frus.py ../scripts/check_cold_chat.py
npm --prefix frontend run typecheck
npm --prefix frontend run build
npm --prefix frontend run smoke
SMOKE_MOBILE=1 npm --prefix frontend run smoke
```

For a protected deployment, securely set `SMOKE_PROTECTION_BYPASS` for the frontend preview and `DEMO_PASSWORD`, configure its server-only API origin/access/protection credentials, then run:

```bash
uv run --directory backend --env-file ../.env python ../scripts/check_cold_chat.py \
  --frontend <protected-frontend-url> --deployment <api-deployment-id> \
  --question 'Why was Lee concerned about British withdrawal from Southeast Asia in 1967? Answer in two sentences with evidence.' \
  --expected-index ff4ec906b580f52266ba9c5dc43a8e6bcf9e7223978745f842f19d3101b9c269 \
  --output ../docs/evidence/issue-3-cold-chat.json
```

Do not probe `/health` first when checking cold startup. The verifier requires the exact backend request/deployment, platform-confirmed cold classification, positive initialization time, progressive content, terminal completion and the actual artifact header. It never repeats the paid chat to manufacture a cold result.

Confirmed test seams: preparation command artifacts/cache and FastAPI chat API with only provider calls stubbed. Browser smoke checks the UI separately. Local browser installation initially lacked the version-matched binary; installing it in `/tmp/lky-playwright` fixed the harness. One real browser attempt's CDP response-body capture failed; subsequent verification captured a cloned stream inside the page. That attempt is included in spend, not counted as a passed acceptance case. No production secrets are in these records.

The independent UI finish review returned **ship**, with no material findings after reviewing both retained fixture captures and shipping UI code. The existing design system was preserved.

Final local validation before code review: **17 backend tests passed**, strict Python typing passed for all five checked modules/scripts, frontend TypeScript passed, production build passed, **5 desktop and 5 mobile browser checks passed**. The only backend warning is the dependency's existing Starlette/httpx deprecation notice. No additional package dependency was needed.

## Access and spend

The temporary frontend browser-verification bypass credential was revoked after acceptance. The API automation credential is retained only because the protected frontend preview requires it for server-to-server access; its project note identifies issue #3 and says to revoke it when this preview is retired. It is stored in Vercel/server configuration, never source or public browser variables. Production environment variables and routing were not changed. The owner can open the protected frontend using their Vercel access plus the existing controlled demo password. This preview is not advertised as an anonymous public release.

The existing dedicated development key has a **$2.50 non-resetting cap**. Observed key usage before indexing at 00:28:19 UTC: **$0.00241360**; after live checks at 01:26:48: **$0.02604981**, an increase of **$0.02363621** over that window. Remaining dedicated-key allowance: **$2.47395019**. Calls were the two seed embeddings, the cold chat, a browser capture attempt, and two passing real browser chats (each chat also embeds its question); deterministic checks made no paid calls. This does not claim to reserve account funds from unrelated keys/projects.

## Remaining limits

No broad corpus/evaluation claim is made: one diplomatic account and two diagnostic queries do not validate generalization, calibrate scores, or prove every future generated claim is supported. Other source categories need separate permitted-use review. Approximate token sizing is explicitly a heuristic. The cold-start result is for the recorded protected preview. CI workflow is updated, but no new remote CI result is claimed until the branch is pushed.

## Standards

Independent code-review axis against `0d5e6086828ec0c9294fd0bde22655ad97e425f1...81956ce`:

No Standards findings. The diff follows the documented single-context vocabulary, keeps source preparation offline per ADR 0001, and preserves the reading surface, typography, status/error treatment, responsive layout, and focus styling in `DESIGN.md`. The commit follows Conventional Commits, and `challenge3.md` is excluded. No actionable baseline smells warrant reporting. **0 documented-standard violations; 0 heuristic findings.**

## Spec

Independent code-review axis against the same fixed point and issue #3:

No confirmed spec findings. No missing/partial requirements within the narrow seed scope, scope creep, or substantiated incorrect behavior were identified. Source provenance/use, offline preparation and reuse, model compatibility, cosine retrieval, citation mapping, expandable evidence and deployment verification are present. The source remains consistently labeled as Galbraith's reported dialogue. Unknown IDs receive no fabricated metadata or links. The reviewer inspected implementation and retained evidence without making paid calls or repeating deployment verification.

Review totals: **Standards 0 findings; Spec 0 findings; no worst issue on either axis.** No code fixes were required. This record is committed separately after the implementation review.

These were the initial inspection results. A later live support check identified the temporal defect described above; the historical “no findings” result must not be read as a verdict on every generated claim.

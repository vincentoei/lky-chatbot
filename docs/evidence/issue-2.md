# Issue #2 acceptance evidence

Ticket: [Deploy a streamed LKY persona chat](https://github.com/vincentoei/lky-chatbot/issues/2).

Started from updated `origin/main`, commit `656b7a0d7681eea8b7d89d5ba78961402a88cafb`, on `feat/issue-2-streamed-chat`. Existing untracked glossary, ADR, and build-plan documents were read and left untouched. This milestone adds no retrieval, corpus, citations, or conversation resolver.

Verification date: 2026-12-03. **Current status:** the development key is separate and capped at $2.50; cold-start acceptance passed in a protected API preview (900 ms initialization), and CI passes desktop/mobile checks. See [the current acceptance record](issue-2-cold-acceptance.md). Local test results are separate from deployed evidence. Production is password protected and intended only for controlled test usage.

| Acceptance criterion | Evidence | Verification limits |
| --- | --- | --- |
| Two Vercel projects; frontend reaches API after cold start | Separate `frontend` and `backend` projects/configuration, documented in README | Passed: deployed frontend reached a cold protected API preview; exact request, 900 ms initialization, streamed completion. See current acceptance record. |
| Streamed content and explicit completion from configurable OpenRouter generator | `backend/tests/test_chat.py`: real API validation/stream lifecycle with HTTP transport stub; configurable generator; explicit `done` | Real deployed OpenRouter checks passed on desktop/mobile and through the streamed HTTP endpoint |
| Interpretation notice; no invented historical quotations/citations | Always-visible interface notice; `SYSTEM_PROMPT` prohibits unsupported attributions/quotes/citations; output rendered as plain text without citation links | One real quote request refused to invent a quote/citation, but made an unsupported global absence claim; see quality limitation below |
| Reject invalid/oversized requests; bounded work/retries; usable errors | API tests cover malformed authorization rejection, strict schema, blank/oversized inputs, malformed JSON, byte limit, missing access/configuration, provider HTTP errors, interrupted/malformed streams, output character limit, transient retries; browser checks show failure/Stop as Incomplete | 40 s deadline/15 s HTTP timeout configured; no exhaustive load testing |
| Server-side credentials; controlled usage and credit limits | Frontend Basic auth; backend bearer auth; disable switch defaults off; secrets ignored; provider/token not in browser variables; anonymous browser HTTP checks pass | Superseded by a dedicated $2.50 non-resetting development key and a budget allocation preserving $4; see follow-up. Account cash remains shared; no global rate limiter in this milestone |
| Automated actual API stream lifecycle and deployment smoke | Eight API behavior tests; five local browser checks pass at desktop and mobile sizes using delayed provider and real network servers; final deployed desktop/mobile checks each pass 3 with 2 fixture-only skips | Deployed failure injection uses no fixture endpoint; failure/Stop paths verified locally only |
| Reproducible setup, environment names, deployed evidence, budget | Locked dependencies, README, `.env.example` files, CI workflow, this evidence record | Deployed URLs, generator settings, stream timings, screenshots, and accounting limitations below |

## Local verification

- API behavior: full suite after review fixes: 7 passed in 0.98 s.
- `mypy app.py`: success, strict mode.
- Frontend TypeScript: success.
- Next.js production build: success, webpack builder.
- Desktop 1280 × 900 browser checks after review fixes: 5 passed in 3.7 s.
- Mobile 390 × 844 browser checks after review fixes: 5 passed in 3.7 s; screenshot inspected for readable notice, controls, answer, and no horizontal overflow.
- Browser access test explicitly clears inherited HTTP credentials; anonymous page/API requests return 401. Missing frontend password was independently checked to return 503.
- Local fixture yields a first delta and delays the terminal event; browser asserts partial content is visible while status is Receiving answer, then verifies Complete. Failure and cancellation retain Incomplete states.

## Budget observations

Read-only OpenRouter key metadata initially reported $50 cap/$0 usage. The user lowered the shared key cap to $10. Before this chatbot's paid tests, metadata reported $0.0193405 usage/$9.9806595 remaining. That earlier activity is on a shared key and is not attributed to this ticket. All local deterministic tests used a stub and cost no provider credit. No key values are recorded here.

## Initial deployed integration

- Frontend: https://lky-chatbot-web.vercel.app — Next.js 16.5.0 / TypeScript / Tailwind 4.3.5, Root Directory `frontend`, Node 22.
- API: https://lky-chatbot-api.vercel.app — FastAPI / Python 3.12, Root Directory `backend`.
- Git connection: both projects point to `vincentoei/lky-chatbot`, production branch `main`. This ticket was deployed with the CLI from the working branch; no merge to main or branch push was performed.
- API deployment: `dpl_8Y8UT6wcB3VHFYWRkdersh2xtrgL`, immutable URL https://lky-chatbot-8ips7zz4b-vincent-oeis-projects.vercel.app.
- Frontend deployment: `dpl_D1pjWyG1J98jrRdg6uZE7ua8Bm3X`, immutable URL https://lky-chatbot-8ecafeggf-vincent-oeis-projects.vercel.app.
- Both initial deployment results report READY. Production aliases permit application authentication; immutable deployment URLs also carry Vercel protection.
- Real generator: `openai/gpt-4.1-mini`; prompt version `prompt-only-v1`; temperature 0.5; maximum 512 output tokens; provider fallbacks disabled.
- Desktop deployed smoke: 2 passed in 6.3 s; mobile: 2 passed in 4.3 s. Each performs one short real generation, verifies Complete, reload reset, layout overflow, and 401 without demo credentials. Two local-fixture tests are intentionally skipped on deployments.
- The initial screenshots were inspected; the linked [desktop](issue-2-desktop.png) and [mobile](issue-2-mobile.png) files now show the final deployment smoke. These show generated interpretation, not historical statements.
- Separate real deployed HTTP stream: 53 delta events; first delta at 1.158 s, explicit `done` at 1.941 s from request start. See [stream sample](issue-2-stream.json). This proves that the deployed frontend proxy forwards progressive events rather than buffering until completion.

## Cold-start evidence and remaining gap

Vercel function-invocation metadata confirms the Python app cold-started on the deployment's automatic asset/page probes at 16:10:28–29 UTC. Recorded cold initialization took 683–816 ms and peak memory was 193 MB. Those probes requested `/`, `/favicon.ico`, and `/favicon.png`, which correctly returned 404 because this API serves `/health` and `/chat`.

Subsequent frontend-originated `/chat` invocations returned HTTP 200 with `pathType=streaming_func`, Python 3.12 in `iad1`, durations 1379–1531 ms, and peak memory 202–203 MB. Vercel classified these as `hot`. Thus a cold boot and later frontend-to-API streaming are both observed, but a `/chat` invocation itself classified as cold remains unverified: deployment probes warmed the instance before the controlled browser request. No claim is made that hot-request latency equals cold-chat latency.

Reproduce telemetry with:

```bash
vercel logs function-invocations --cwd backend --scope vincent-oeis-projects --project lky-chatbot-api --since 20m --limit 20 --json
```

A follow-up first-request test after platform scale-to-zero can close the cold-chat gap; Vercel does not expose a deterministic per-request cold-start switch here.

## Paid usage and quality limits

The initial implementation initiated five short paid generation requests: initial desktop/mobile, the stream/quotation refusal sample, and final desktop/mobile after review fixes. There were no embeddings or quality-evaluation batches. Key metadata initially lagged the tests; the final fresh snapshot reported $0.05889835 usage and $9.94110165 remaining with a $10 non-resetting cap. The increase from the pre-test shared-key snapshot is $0.03955785. This is shared-key activity, potentially subject to accounting delay, and cannot be attributed solely to this chatbot. Exact settled per-request cost and independent enforcement of the $4 reviewer reserve remain unverified. No unrestricted reviewer traffic was invited.

The quotation sample declined to supply a quotation or fabricated source metadata. It also claimed that no verified records exist on that subject, which this baseline cannot establish. This is an observed prompt-only quality limitation, not historical evidence. The visible interpretation notice and absence of citation links remain necessary; the sample does not establish general factual reliability or resistance to all prompt injections.

No live provider-failure injection, multi-instance load test, global rate-limit verification, or final reviewer-access check was performed. Those are not claimed by the local fixture checks. Existing glossary, ADR, build plan, local assessment, and credentials were excluded from staging and deployment uploads.

## Review and follow-up fixes

The implementation was committed as `1851607`, then reviewed against `main` (`656b7a0`) in two independent axes. Follow-up fixes are in `53d69ef`.

### Standards

- Setup discrepancy: nested Vercel-generated `.env*` ignores excluded the documented templates. Fixed with child exceptions and committed placeholder-only `backend/.env.example` / `frontend/.env.example`.
- Judgement call, possible Duplicated Code: repeated test environment setup. Replaced with a small enabled-demo fixture.
- Follow-up inspection reported no additional documented-standard violations or material smell findings.

### Spec

- Setup templates were missing from the first commit. Fixed in `53d69ef`.
- Cold `/chat` integration and settled shared-budget/reserve enforcement remain explicitly unverified as described above.
- No scope creep found. Follow-up inspection found no concrete regression.

Two original Standards findings (both resolved); one original Spec code defect (resolved), plus two disclosed operational evidence gaps. Worst remaining item within Spec is the unverified cold `/chat` path; Standards has no open findings.

Additional review hardening: a new public API check reproduced a 500 for non-ASCII authorization; comparing bytes now returns 401. The frontend proxy now rejects mismatched Origin (403) and non-JSON requests (415) before provider work, preventing browser form submissions from using ambient Basic-auth access. A new smoke check reproduced the missing origin guard before the fix. Same-origin browser streaming and the new rejection check pass at both viewport sizes. Smoke ports 3122/8122 isolate checks from other local development servers, which were left untouched. A fresh-checkout TypeScript check without a `.next` directory also passed.

## Final deployment verification after review fixes

Deployed application source: `53d69ef`. Subsequent commits update evidence/documentation only.

| Project | Final deployment | Immutable URL | Result |
| --- | --- | --- | --- |
| API | `dpl_ETJ8U7tvQwVe8A9ZqieTfvCrVRc4` | https://lky-chatbot-jnuqhbvr2-vincent-oeis-projects.vercel.app | READY |
| Frontend | `dpl_EEt1y3JfFgKi76jeRHwZfEzEjoE5` | https://lky-chatbot-775clcg3s-vincent-oeis-projects.vercel.app | READY |

Production aliases remain https://lky-chatbot-api.vercel.app and https://lky-chatbot-web.vercel.app.

- Final deployed desktop: **3 passed, 2 fixture-only skips**, 7.4 s.
- Final deployed mobile: **3 passed, 2 fixture-only skips**, 6.4 s.
- These checks confirm same-origin browser generation through the new request guard, explicit Complete, refresh reset, no horizontal overflow, 401 for anonymous access, 403 for cross-origin generation, and 415 for non-JSON generation. Rejection checks make no paid call.
- Final local browser: **5 passed** at each viewport, including provider failure and Stop. API behavior: **7 passed**. Strict Python and frontend typing pass, and the production build passes.
- GitHub Actions is configured but was not run remotely because this branch was not pushed. Its checks were run locally.
- Final sanitized Vercel invocation metadata: [API and frontend records](issue-2-invocations.json). Cold-chat status remains subject to the platform classifications in those records; initial cold probes are described separately above.
- Access: username `demo`, password stored in the ignored root `.env` under `DEMO_PASSWORD`; no credentials appear in this evidence. Both environment templates are tracked. A final staging audit excludes `.env`, provider/access secrets, `challenge3.md`, and the pre-existing local planning documents.

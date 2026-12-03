# Issue #2 acceptance evidence

Ticket: [Deploy a streamed LKY persona chat](https://github.com/vincentoei/lky-chatbot/issues/2).

Started from updated `origin/main`, commit `656b7a0d7681eea8b7d89d5ba78961402a88cafb`, on `feat/issue-2-streamed-chat`. Existing untracked glossary, ADR, and build-plan documents were read and left untouched. This milestone adds no retrieval, corpus, citations, or conversation resolver.

Verification date: 2026-12-03. Local test results are separate from deployed evidence. Production is password protected and intended only for controlled test usage.

| Acceptance criterion | Evidence | Verification limits |
| --- | --- | --- |
| Two Vercel projects; frontend reaches API after cold start | Separate `frontend` and `backend` projects/configuration, documented in README | Both production projects are READY; cold-start details and limits below |
| Streamed content and explicit completion from configurable OpenRouter generator | `backend/tests/test_chat.py`: real API validation/stream lifecycle with HTTP transport stub; configurable generator; explicit `done` | Real deployed OpenRouter checks passed on desktop/mobile and through the streamed HTTP endpoint |
| Interpretation notice; no invented historical quotations/citations | Always-visible interface notice; `SYSTEM_PROMPT` prohibits unsupported attributions/quotes/citations; output rendered as plain text without citation links | One real quote request refused to invent a quote/citation, but made an unsupported global absence claim; see quality limitation below |
| Reject invalid/oversized requests; bounded work/retries; usable errors | API tests cover strict schema, blank/oversized inputs, malformed JSON, byte limit, missing access/configuration, provider HTTP errors, interrupted/malformed streams, output character limit, transient retries; browser checks show failure/Stop as Incomplete | 40 s deadline/15 s HTTP timeout configured; no exhaustive load testing |
| Server-side credentials; controlled usage and credit limits | Frontend Basic auth; backend bearer auth; disable switch defaults off; secrets ignored; provider/token not in browser variables; anonymous browser HTTP checks pass | Shared key cap confirmed $10, no reset; separate $4 reserve cannot be guaranteed against other-project usage; no global rate limiter in this milestone |
| Automated actual API stream lifecycle and deployment smoke | Six API behavior tests; four local browser checks pass at desktop and mobile sizes using delayed provider and real network servers; deployed desktop/mobile checks each pass 2 with 2 fixture-only skips | Deployed failure injection uses no fixture endpoint; failure/Stop paths verified locally only |
| Reproducible setup, environment names, deployed evidence, budget | Locked dependencies, README, `.env.example` files, CI workflow, this evidence record | Deployed URLs, generator settings, stream timings, screenshots, and accounting limitations below |

## Local verification

- API behavior: full suite: 6 passed in 0.98 s.
- `mypy app.py`: success, strict mode.
- Frontend TypeScript: success.
- Next.js production build: success, webpack builder.
- Desktop 1280 × 900 browser checks: 4 passed.
- Mobile 390 × 844 browser checks: 4 passed; screenshot inspected for readable notice, controls, answer, and no horizontal overflow.
- Browser access test explicitly clears inherited HTTP credentials; anonymous page/API requests return 401. Missing frontend password was independently checked to return 503.
- Local fixture yields a first delta and delays the terminal event; browser asserts partial content is visible while status is Receiving answer, then verifies Complete. Failure and cancellation retain Incomplete states.

## Budget observations

Read-only OpenRouter key metadata initially reported $50 cap/$0 usage. The user lowered the shared key cap to $10. Before this chatbot's paid tests, metadata reported $0.0193405 usage/$9.9806595 remaining. That earlier activity is on a shared key and is not attributed to this ticket. All local deterministic tests used a stub and cost no provider credit. No key values are recorded here.

## Deployed integration

- Frontend: https://lky-chatbot-web.vercel.app — Next.js 16.5.0 / TypeScript / Tailwind 4.3.5, Root Directory `frontend`, Node 22.
- API: https://lky-chatbot-api.vercel.app — FastAPI / Python 3.12, Root Directory `backend`.
- Git connection: both projects point to `vincentoei/lky-chatbot`, production branch `main`. This ticket was deployed with the CLI from the working branch; no merge to main or branch push was performed.
- API deployment: `dpl_8Y8UT6wcB3VHFYWRkdersh2xtrgL`, immutable URL https://lky-chatbot-8ips7zz4b-vincent-oeis-projects.vercel.app.
- Frontend deployment: `dpl_D1pjWyG1J98jrRdg6uZE7ua8Bm3X`, immutable URL https://lky-chatbot-8ecafeggf-vincent-oeis-projects.vercel.app.
- Both deployment results report READY. Production aliases permit application authentication; immutable deployment URLs also carry Vercel protection.
- Real generator: `openai/gpt-4.1-mini`; prompt version `prompt-only-v1`; temperature 0.5; maximum 512 output tokens; provider fallbacks disabled.
- Desktop deployed smoke: 2 passed in 6.3 s; mobile: 2 passed in 4.3 s. Each performs one short real generation, verifies Complete, reload reset, layout overflow, and 401 without demo credentials. Two local-fixture tests are intentionally skipped on deployments.
- Screenshots inspected: [desktop](issue-2-desktop.png), [mobile](issue-2-mobile.png). These show generated interpretation, not historical statements.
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

Exactly three short paid generation requests were initiated for this ticket: desktop, mobile, and the stream/quotation refusal sample. There were no embeddings or quality-evaluation batches. Key metadata after these tests still reported $0.0193405 usage and $9.9806595 remaining with a $10 non-resetting cap. This is a shared-key snapshot, potentially subject to accounting delay; it is not evidence that these generations cost zero. Exact settled per-request cost and independent enforcement of the $4 reviewer reserve remain unverified. No unrestricted reviewer traffic was invited.

The quotation sample declined to supply a quotation or fabricated source metadata. It also claimed that no verified records exist on that subject, which this baseline cannot establish. This is an observed prompt-only quality limitation, not historical evidence. The visible interpretation notice and absence of citation links remain necessary; the sample does not establish general factual reliability or resistance to all prompt injections.

No live provider-failure injection, multi-instance load test, global rate-limit verification, or final reviewer-access check was performed. Those are not claimed by the local fixture checks. Existing glossary, ADR, build plan, local assessment, and credentials were excluded from staging and deployment uploads.

# Issue #2 follow-up: development budget and cold chat

**Historical record:** this documents the earlier budget isolation and unsuccessful cold attempts. The cold-chat gap was subsequently resolved by [the passing protected-preview acceptance check](issue-2-cold-acceptance.md). Statements below describe the earlier state; no warm invocation is relabeled cold.

## Dedicated development credit cap

The user supplied a separate chatbot development key. Read-only OpenRouter metadata confirmed a **$2.50 credit cap, no reset, and $0 initial usage**. The credential was saved as `OPENROUTER_API_KEY` in the ignored root `.env` (permissions 0600), uploaded as the API project's sensitive production variable, and deployed. The other project's shared $10 key was not modified. There is no fallback to the shared key.

A cap is permission to spend up to that amount, not an automatic charge or a deposit. Real generation requests consume credit; the deterministic API tests and local browser fixtures do not. An enabled demo receives no scheduled/background model calls from this application. With enough real requests, a key may reach its cap, at which point OpenRouter rejects further work. The existing API tests cover the resulting provider 402 failure state without deliberately spending the cap.

The separate key isolates future chatbot development usage. It does not ring-fence account cash from unrelated applications using the same OpenRouter account. The $4 reviewer allocation remains a project spending rule; final public traffic controls are still a later milestone.

Conservative remaining allocation, accommodating the user's chosen $2.50 key cap:

| Allocation | Maximum USD |
| --- | ---: |
| Historical shared-key testing allowance, rounded up | 0.10 |
| Dedicated chatbot development key | 2.50 |
| Embeddings | 0.50 |
| Evaluation, reduced from the original $3 planning ceiling | 2.90 |
| Reviewer/demo reserve | 4.00 |
| Total | 10.00 |

The historical allowance conservatively exceeds all shared-key usage observed at the switch ($0.05919355), even though some belonged to another project. Reviewers must use their later demo allocation rather than increasing or replacing this development cap. Unused allowances need not be spent.

Provider references: [OpenRouter credit limits](https://openrouter.ai/docs/api/reference/limits), [management-key requirements](https://openrouter.ai/docs/guides/overview/auth/management-api-keys). The supplied normal inference keys do not have management access; only the user-created dedicated key was installed.

## Cold-chat attempts and verification

Four controlled attempts were made, without provider retries beyond the existing bounded API policy:

1. A browser request after the idle interval streamed and completed; Vercel classified `/chat` as **hot**.
2. A fresh API deployment with the dedicated key streamed 26 deltas, first at 1.686 s and completion at 2.057 s; Vercel again classified `/chat` as **hot**.
3. Static metadata/favicon routes removed the observed automatic Python probes. The first subsequent chat streamed and completed, but Fluid pre-warming still resulted in **hot**. See [warm control](issue-2-warm-control.json), whose verifier correctly rejects cold proof.
4. A controlled deployment after setting project Fluid compute off also streamed and completed, with `/chat` still classified **hot**. See [recorded cold-test attempt](issue-2-cold-chat.json): HTTP 200, `streaming_func`, first delta 1.444 s, completion 1.933 s, `coldStartDurationMs=-1`, `verified_cold=false`.

The temporary Fluid setting was restored to **true** afterward. Authentication, request/output limits, provider routing, and frontend code were unchanged. No concurrency flood, intentional crash, synthetic startup delay, or extra project was used to manufacture a cold metric.

[Vercel describes automatic pre-warming and cold-start prevention](https://vercel.com/blog/scale-to-one-how-fluid-solves-cold-starts). This session did not find a supported deterministic per-request cold-start control. Therefore **a frontend-originated `/chat` invocation classified cold remains unverified**. Actual cold initialization on earlier platform probes and successful deployed streaming are separately established in the original record. The failed cold assertion is not an application streaming failure.

## Reproduction and probe routing

The new static `backend/public/deployment.json` describes the API without claiming process/provider health. Root and favicon requests are served through Vercel's CDN and no longer initialize FastAPI. `/health` remains the process-health endpoint; `/chat` remains authenticated generation. These routes follow [Vercel's documented FastAPI public-directory support](https://vercel.com/docs/frameworks/backend/fastapi#the-public-directory).

After a fresh API deployment, run from the repository root with the actual deployment ID:

```bash
uv run --directory backend --env-file ../.env python ../scripts/check_cold_chat.py \
  --deployment <api-deployment-id> \
  --output ../docs/evidence/issue-2-cold-chat.json
```

This makes exactly one potentially paid frontend request, then reads Vercel invocation logs using pinned CLI 68.5.0. It forwards the API platform request ID through the frontend as `X-API-Request-Id`, then requires that exact ID in the invocation logs. It saves network-chunk timing and sanitized metadata, never credentials or answer text. A successful exit requires one exact-ID HTTP-200 cold `streaming_func` invocation, positive cold duration, delta content received in multiple network chunks at distinct arrival times, and explicit completion without an error event. Warm, missing, ambiguous, or unsuccessful evidence fails; log reads may retry, paid requests do not.

Local validation: 7 API tests pass; strict typing passes for `app.py` and the verifier. Static routing is verified on Vercel, since the TestClient does not emulate CDN rewrites. Final deployment, usage snapshot, and restored-setting browser verification are recorded below.

## Final restored deployment and usage

- API: `dpl_FmRQgJLJ58gX2Tbmia55qiNw99Du`, READY, https://lky-chatbot-n774ia2z2-vincent-oeis-projects.vercel.app; production alias remains https://lky-chatbot-api.vercel.app.
- Existing frontend remains https://lky-chatbot-web.vercel.app. Its final smoke passed **3 checks with 2 local-fixture skips in 5.6 s**, including real generation/Complete, protected access, and cross-origin/non-JSON rejection.
- Project metadata independently confirmed **Fluid compute restored to true**.
- [Sanitized budget snapshot](issue-2-budget.json): dedicated key limit $2.50, no reset, usage $0.0007112, remaining $2.4992888 Provider accounting may settle later; this is a dated snapshot, not a promise of zero future usage.
- This follow-up initiated seven short model requests: one idle-period check on the old shared key, then six on the dedicated key (fresh deployment, static-probe deployment, controlled Fluid-off test, restored browser smoke, and two diagnostic-correlation checks). There were no paid retries by the verification runner or spending-cap exhaustion test. Initial implementation tests are listed separately in the original record.
- Final API regression suite: **7 passed in 1.08 s**. Strict Python typing covers the app and the new verifier; no frontend application code changed.
- Credentials stay in ignored `.env` and sensitive Vercel storage. No key value or hash is included in these artifacts. Original untracked glossary, ADR, build plan, and local assessment remain untouched.

Outcome: **dedicated development spending is isolated and verified**; **a platform-classified cold chat is still unverified after the recorded targeted attempts**. That remaining evidence gap must be carried forward rather than marking issue #2 fully verified.

## Follow-up review

### Standards

No findings.

### Spec

The review identified a possible false association between a stream and unrelated cold metadata when matching only by deployment/time. This was fixed by forwarding and matching the exact backend platform request ID. The verifier now also records network chunks and requires progressive delta content across chunks. The reviewer confirmed the fix and found no new regression. The local browser fixture supplies the platform header and verifies that it survives the real frontend proxy; all 5 local browser checks pass after the fix, with strict Python/frontend typing and the production build also passing. These diagnostic improvements do not turn earlier warm records into cold proof.

## Final exact-request diagnostic

The final frontend deployment is `dpl_CUNTZgGuZgUeXM72ktzLE7AiB9DP`, READY, https://lky-chatbot-3ya2ohxto-vincent-oeis-projects.vercel.app. The production frontend alias is unchanged.

The [correlated production check](issue-2-correlated-check.json) captured 12 network chunks and an API request ID matching exactly one Vercel invocation. First delta arrived at 2.181 s and explicit completion at 2.712 s. The matched invocation was **hot**, so `verified_cold=false` and the verifier exited nonzero, as intended. This confirms deployed header propagation and chunk capture without claiming cold proof.

An earlier diagnostic call completed its stream but the first-use pinned CLI launch timed out before evidence could be saved; that paid call is included in the counts above. The runner now prepares the pinned CLI before paid work, saves stream evidence before log reads, and handles log timeouts without losing it. The subsequent manual verification is also counted; there is no automatic paid retry loop.

Final verification after hardening: 7 API tests pass, strict Python typing passes for the app/verifier, frontend typing and build pass, and all 5 local browser checks pass. Review totals: Standards 0 findings; Spec 1 diagnostic defect, fixed, plus the disclosed cold-chat evidence gap. The budget-isolation gap is resolved for this application's development usage; the platform-classified cold-chat gap remains open.

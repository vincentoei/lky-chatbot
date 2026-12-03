# Issue #2: cold-start acceptance and CI — passed

Verified on 2026-12-04 (Asia/Jakarta). This record supersedes the earlier cold-chat evidence gap in [the initial record](issue-2.md) and [the historical follow-up](issue-2-followup.md).

## Cold-start acceptance

**Passed:** the deployed, password-protected Next.js frontend reached the FastAPI backend after a real cold start, received progressive OpenRouter answer content, and received explicit completion.

| Observation | Evidence |
| --- | --- |
| Frontend | Production frontend project, deployment `dpl_HLTPvzjrVtMCWsYotTZeYTVFMbdf` |
| API | Protected preview of the existing API project, deployment `dpl_DxUpfwMgsMANL41USxyAJLTvXqq8` |
| Matching API request ID | `56bqt-1796319420738-4b16efe262ab` |
| API request timestamp | `2026-12-03T17:37:00.738Z` |
| Platform start classification | `cold` |
| Cold initialization | **900 ms** |
| Response | HTTP 200, `streaming_func`, Python 3.12 |
| Received stream | **30 delta events, then `done`, across 13 total network chunks** (12 content-bearing) |
| First delta / completion | **3.302 s / 3.710 s**, measured from the frontend request |
| Verifier result | **`verified_cold: true`, exit 0** |

The [raw acceptance record](issue-2-preview-cold-acceptance.json) contains network-chunk timing and the exact matching backend invocation. The frontend forwards the platform API request ID; the verifier requires that exact ID, deployment, `/chat` path, positive cold duration, successful streaming response, progressive chunks, and terminal completion without an error. It did not relax the cold-start assertion or infer cold from elapsed idle time.

The client was the HTTP verifier calling the deployed frontend's `/api/chat` route. Browser rendering and error/Stop behavior are checked separately by browser smoke tests. The real cold request used the capped OpenRouter development key; ordinary CI uses provider stubs.

### Why a protected preview

Production invocations continued to be classified hot, including a new Python bundle ([record](issue-2-new-bundle-cold-check.json)). Vercel documents [function caching](https://vercel.com/changelog/faster-deploys-with-improved-function-caching) and [production pre-warming](https://vercel.com/docs/fluid-compute).

The controlled check used the same two Vercel projects and the same application code, with a protected API preview instead of the pre-warmed production API. A temporary, server-only `API_PROTECTION_BYPASS` authenticated the frontend server through Vercel's preview protection. The browser demo password and the FastAPI `API_ACCESS_TOKEN` remained required. The platform classified this actual chat request cold.

This establishes the cold execution path in a protected preview. It does **not** measure production cold-start frequency or promise 900 ms initialization on every deployment. Historical warm-only records remain unchanged.

### Cleanup and normal production

After the passing check:

- Restored frontend `API_BASE_URL` to `https://lky-chatbot-api.vercel.app` and redeployed.
- Removed `API_PROTECTION_BYPASS` from frontend production configuration.
- Revoked the dedicated test automation credential, confirmed its removal from the project, and removed it from the ignored local `.env`.
- Removed all four temporary, branch-scoped API preview variables (`OPENROUTER_API_KEY`, `API_ACCESS_TOKEN`, `OPENROUTER_MODEL`, `DEMO_ENABLED`). Future preview deployments therefore fail closed unless explicitly configured again.
- Kept normal production Fluid compute enabled; no runtime delay, process crash, traffic flood, extra project, or weakened application authentication was used.
- Confirmed production `/health` reports the configured generator and `environment: production`, without provider work.
- Ran the restored production browser suite **after revocation**: **3 passed, 2 fixture-only skips**, including real generation/Complete, protected access, and cross-origin/non-JSON rejection.

The preview deployment remains protected by Vercel. Revocation prevents reuse of the temporary test credential. No secret value or key hash appears in the evidence.

### Reproduction

1. Configure a branch-scoped protected API preview with the same capped key, generator, API access token, and explicit demo enable switch. Deploy the API project to preview; leave root/favicon probes on the static CDN routes. Do not call `/health` before the first chat if testing a fresh process.
2. Create a dedicated temporary Vercel automation credential. During a controlled test window, configure the frontend server's `API_BASE_URL` to the preview's immutable URL and `API_PROTECTION_BYPASS` to that credential; deploy the frontend. Keep its demo password gate enabled.
3. Run the existing verifier from the repository root, with credentials in ignored `.env`:

```bash
uv run --directory backend --env-file ../.env python ../scripts/check_cold_chat.py \
  --deployment <api-preview-deployment-id> \
  --output ../docs/evidence/issue-2-preview-cold-acceptance.json
```

4. Restore production routing, remove temporary variables, revoke the test credential, redeploy, and smoke-check normal production. Secrets must be sent through stdin/sensitive environment storage, never URL query parameters or public browser variables.

## Continuous integration

[Workflow](../../.github/workflows/check.yml): **Check streamed baseline**.

- Runs for pull requests, pushes to `main`, and manual dispatch.
- Uses Ubuntu 24.04 and its preinstalled Chrome (`SMOKE_BROWSER_CHANNEL=chrome`), verified in the job log. Local smoke defaults to bundled Chromium. This avoids a redundant browser/system-dependency download that stalled a later runner; test assertions are unchanged.
- Uses read-only repository permissions, cancels superseded runs, and bounds the job at 15 minutes.
- Installs locked Python/Node dependencies, runs **8 API behavior tests**, strict Python typing, TypeScript checks, and a production Next.js build.
- Runs all **5 desktop and 5 mobile browser checks**, using actual local frontend/API servers and a stubbed provider. The fixture also verifies server-only protected-preview authentication through the real frontend proxy.
- Uploads separate `browser-desktop` and `browser-mobile` artifacts for seven days, including failure evidence when available.
- Requires no production credentials and makes **no paid model requests**. The cold-start verifier is manually invoked and is not executed by normal CI.

The expanded workflow passed on GitHub for application commit `eb0ed5fb16ed83f0283d26ddcd687c4df0dd6d0b`: [successful CI run](https://github.com/vincentoei/lky-chatbot/actions/runs/47164412095). Both browser artifact uploads succeeded. Screenshots from CI are fixture evidence, not model-quality evaluation.

Local final validation: **8 API tests passed**, strict Python typing passed, frontend typing/build passed, **5 desktop and 5 mobile browser checks passed**. The health-metadata test failed before implementation and passed afterward; the protected-preview fixture failed before header forwarding and passed afterward.

## Review

### Standards

One low-priority duplication finding: health and chat repeated the default generator. Fixed by sharing `DEFAULT_GENERATOR_MODEL` and rerunning the API suite and typing.

### Spec

No actionable findings. The independent review confirmed that the protected-preview record satisfies the frontend-after-cold-start requirement and correctly avoids claiming production cold latency.

Both requested outcomes are implemented: **cold-start acceptance passed and CI is active/passing**. Final deployment identifiers, the latest CI run, and a dated spend snapshot are recorded alongside the PR as available.

## Final production status

Normal production API: `dpl_E7z6ssxGHdueW2MWagP8Z3P8bZ4V`, https://lky-chatbot-api.vercel.app. Restored frontend: `dpl_3iS6vpW66QD2A78LorDY4643MkX7`, https://lky-chatbot-web.vercel.app. The API review fix only consolidates the shared default generator; generation and startup behavior are unchanged and the API suite/typing pass afterward.

[Sanitized final status](issue-2-ci-cold-status.json) records the configured generator/environment, restored Fluid setting, cleanup confirmation, CI artifact names, and a dated key-usage snapshot. Three short real-model requests were initiated for this check: a warm new-bundle control, the passing preview cold request, and the restored-production browser smoke. Automated CI used no provider credits. Prior evidence records remain available as historical snapshots.

Latest CI state, including the runner-browser setup, is available in [PR checks](https://github.com/vincentoei/lky-chatbot/pull/10/checks). Earlier linked successful runs remain dated evidence for the same behavior suites.

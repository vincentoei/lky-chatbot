# Reviewer demo operations

The public frontend is https://lky-chatbot-web.vercel.app. Its API is a separate Vercel FastAPI project at https://lky-chatbot-api.vercel.app and requires a server-only bearer token. [Release evidence](../evidence/issue-9/acceptance.md) identifies deployed versions and observed behavior.

## Access and rate limit

`PUBLIC_DEMO_ENABLED=true` on the frontend enables signed-out access. Otherwise Basic auth (`demo` / server-side `DEMO_PASSWORD`) remains required; missing password fails closed. Keep previews gated unless explicitly configured. Never expose the bearer/provider credential through `NEXT_PUBLIC_` variables.

The frontend project has an active Vercel Firewall rule described in [web-firewall.json](web-firewall.json). It matches POST paths starting `/api/chat`, with a fixed 60-second window and limit 6 keyed by IP. Counters belong to the platform and are shared across function instances. A rejected request gets HTTP 429, and the browser shows retry guidance while keeping the question editable. The proxy also maps API/provider-facing HTTP 429 into a safe message with `Retry-After: 60`.

[Vercel documents regional counters](https://vercel.com/docs/vercel-firewall/vercel-waf/rate-limiting): the same IP in multiple regions can exceed six total requests, and IP rotation can evade a per-IP rule. NAT users share allowance. This is an abuse throttle, not a global concurrency or spending cap. The API still requires its private token, so normal visitors cannot bypass the frontend by calling it directly. Authenticated backend operators can bypass the frontend limiter and must manage that credential accordingly.

For a new project, apply this JSON with Vercel's [PUT firewall configuration API](https://vercel.com/docs/rest-api/security/put-firewall-configuration), supplying `projectId` and `teamId` plus an operator bearer credential. PUT replaces configuration: first inspect/back up the active config, reconcile existing rules, apply, and GET it again to verify active/valid state. On this project no previous rules existed. Do not overwrite an existing project's unrelated protections. No additional datastore or paid plan was provisioned. A path-keyed shared allowance was rejected as Enterprise-only; the deployed rule uses the supported IP key.

## Pause, recover and inspect usage

Set backend `DEMO_ENABLED=false` and redeploy the API to pause new generation. Missing/other values also pause. Existing in-flight calls can finish. Setting frontend `PUBLIC_DEMO_ENABLED=false` and redeploying restores Basic auth; keep `DEMO_PASSWORD` configured. For an immediate emergency, disable the provider key or deploy a deny rule on frontend chat POSTs; changing a Vercel environment variable alone does not update an existing function. Recover by redeploying with `DEMO_ENABLED=true` and checking a real question. Do not add a deliberately failing paid provider route to production.

The server bounds the body (48,000 bytes), current question (2,000 characters), input history (24 exchanges, up to 6 retained within 6,000 conservative byte-tokens), retrieved evidence (5 passages / approximately 4,000 tokens), output (1,024 tokens / 8,000 characters), provider attempts (at most two generation attempts before output), resolver (one 6-second call) and deadlines. Partial answers are never retried. Backend tests cover disabled/unconfigured generation, invalid input, history, retry bounds, attribution plumbing and failures; browser checks cover incomplete output and recovery.

Read accounting without generating answers:

```bash
uv run --directory backend --env-file ../.env python ../scripts/report_usage.py \
  --output /tmp/usage.json
```

The report shows current-key cap, usage, remaining allowance and reset, funded account balance, and a conservative project total including $1.97 prior-key/history usage once. Metadata can lag, and account balance includes other activity. Historical category receipts were not reconstructed. The current provider key's existing $10 lifetime limit with no reset remains; adding prior-key usage means it is not a $10 aggregate project cap. The owner explicitly waived lowering this cap and the original $10/$4 financial delivery gates in issue #9. No financial guarantee is claimed and no provider cap was raised. Remaining reviewer funds are an observation, not a reserved account partition.

## Deploy the evaluated artifacts

Use Node.js 22 and Python 3.12. Keep the Vercel production branch `main`; issue #9 can be deployed from an explicit committed branch snapshot without merging or changing the parent issue. Link two existing projects: `backend` Root Directory / FastAPI, `frontend` Root Directory / Next.js. Both `vercel.json` files set 60-second function limits. The API includes `data/**`; source preparation/cache/tests are excluded by deployment ignores. The committed index is read-only and is not rebuilt during deployment or startup.

Set the server variables from the examples. In addition to credentials, select dense / GPT-5.4 / GPT-4.1-mini resolver / text-embedding-3-small at 1536 dimensions, and the retrieval values in [the submission notes](../submission.md#actual-selected-configuration). Set matching fresh `API_ACCESS_TOKEN` values on both projects and `API_BASE_URL` on the frontend. Use sensitive environment storage and stdin/API bodies; never secret values in shell arguments. Configure platform rate limiting before enabling public access. Production environment variables do not configure previews.

Deploy API first, then frontend. A later automatic deployment from `main` supersedes a manually deployed branch snapshot; merge through normal review to retain the release on future main deployments. For CLI deployment from a monorepo, run at repository root with the intended linked project or `VERCEL_PROJECT_ID`/`VERCEL_ORG_ID`; Root Directory must be applied once. A clean `git archive` of the committed release avoids uploading untracked local material. Confirm READY, aliases, loaded artifact hash, model/configuration and signed-out access. For cold verification use the pinned CLI and public frontend:

```bash
uv run --no-env-file --directory backend python ../scripts/check_cold_chat.py \
  --public --deployment <api-deployment-id> \
  --expected-index 3a5f53e5c0db0859369cdbfd084f94a740371b5e370c7d4ac812e41675dc4347 \
  --question 'What economic priorities did Lee emphasize to Carter in October 1977? Answer in two sentences.' \
  --output /tmp/cold-chat.json
```

Use `--vercel-bin /absolute/path/to/vercel` if a pinned installed CLI executable is available instead of the default npm launcher. This makes one paid question and correlates it with Vercel invocation metadata. A warm invocation does not pass cold verification. The verifier never retries paid requests to manufacture a cold result. Save cold initialization, streaming chunks, index identity, peak memory and the actual bundle metadata separately if platform probes prewarm the process.


## Cold initialization without paid questions

[Production cold evidence](../evidence/issue-9/cold-initialization.json) correlates a single signed-out `GET /health` with Vercel metadata using the suffix of `x-vercel-id` as `requestId`, the exact deployment ID and `/health` path. The response reports the loaded frozen index; FastAPI lifespan constructs the index and retriever before responding. Observed initialization: 839 ms, peak memory 258 MB of 2,048 MB. The older warm chat capture still establishes streaming separately; `verified_cold` in that record remains false.

Capture response headers and JSON, then immediately run `vercel logs function-invocations --cwd backend --scope vincent-oeis-projects --project lky-chatbot-api --deployment <id> --since 25m --limit 100 --json`. Accept only an exact request/deployment match with HTTP 200, `functionStartType=cold`, positive `coldStartDurationMs`, and the expected response index hash. A hot result remains unverified; do not loop paid questions. Our 24-hour log query returned HTTP 402: invocations older than 30 minutes require Observability Plus. No add-on was purchased.

[Vercel Fluid compute documentation](https://vercel.com/docs/fluid-compute) describes production prewarming, dynamic instance reuse and the per-deployment `fluid` setting. Disabling Fluid changes runtime behavior and does not constitute evidence for the existing production configuration. No documented force-cold control was found in the inspected docs, and no production runtime setting was changed. The observed cold request occurred naturally after idle time; idle duration alone never proves a cold start. Use the strict paid chat verifier only when a combined cold stream capture is specifically needed.

The subsequent [real NAS browser chat](../evidence/issue-9/nas-fallback-live.json) also correlated to a cold invocation (843 ms, 257 MB) and completed with the frozen index hash. This is browser completion evidence, not a transport-chunk timing capture.

## NAS archive fallback

Original URLs are retained. The [NAS metadata page](https://www.nas.gov.sg/archivesonline/speeches/record-details/784ae26c-115d-11e3-83d5-0050568939ad) still identifies the June 2004 speech and links its [official document](https://www.nas.gov.sg/archivesonline/data/pdfdoc/2004061002.htm). Both returned HTTP-probe 200 but browser CloudFront 403 here. This establishes environment/client-dependent access, not a changed URL or a diagnosed NAS firewall rule. No bypass was attempted.

The frontend allows fallback links only for the 267 NAS IDs marked reviewed and explicitly display/redistribution-permitted in the manifest at `c98ff0429e58802b2aac619c4963b86d6f1d8bb5`. Links point to selected text, locators and context at that immutable commit. Permission remains owner-reported; written terms were not independently inspected. Revisit the allowlist only with an explicitly reviewed corpus release. GitHub availability is external too: browser access passed while an additional HTTP-client probe returned 429.

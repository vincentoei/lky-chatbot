# Issue #5: BM25 and reciprocal rank fusion

Implemented on `feat/issue-5-bm25-rrf` from updated main `dc819115d335060877108997a10e60d30a647335`. Scope: [issue #5](https://github.com/vincentoei/lky-chatbot/issues/5); current-chat rewriting, held-out evaluation and final deployment remain separate work. The corpus artifact and generator/prompt are unchanged. Initial implementation and cached comparisons made no provider calls. The cold-start follow-up below initiated one real chat request through a protected preview; no source acquisition or document embedding was needed.

## Acceptance evidence

| Criterion | Evidence | Limits |
| --- | --- | --- |
| BM25 uses the same stable passages; dense/BM25/hybrid selectable in server and evaluation configuration | `backend/retrieval.py` builds lexical statistics directly from `DenseIndex.passages`. `RETRIEVAL_MODE` selects the API path; `/health` reports configuration. `backend/evaluate_retrieval.py --modes` compares the same artifact without rebuilding it. API tests `test_bm25_specific_term_reaches_generator_and_resolves_evidence` and `test_semantic_and_fused_candidates_reach_the_same_complete_chat_path` pass. | Lexical statistics and overlap shingles are constructed once in memory at startup from the prebuilt artifact text. No separately persisted BM25 artifact is needed. |
| Equal-weight RRF, passage identity merge, one-based ranks, constant 60, up to 20 candidates per retriever | `test_local_diagnostics_explain_fusion_without_exposing_scores_to_visitors` checks the literal worked-example result `0.031778058007566206` for the same passage at dense rank 5 / lexical rank 1 and verifies identity deduplication. `test_default_candidate_cap_and_context_limit_are_independent` checks 20 candidates in each list with ranks 1–20 and five selected passages. | Settings remain tunable; ranking scores establish ordering, never evidence confidence. Tests do not reproduce the fusion formula. |
| Remove heavy overlap and bound generation context to approximately 4–6 useful passages within budget | `test_context_removes_heavy_overlap_and_fills_from_later_candidates` checks five passages after discarding a near-duplicate. `test_context_budget_skips_oversized_passage_without_truncating_evidence` checks a reduced budget, an oversized leading passage and intact selected texts. Defaults: five passages, 4,000 estimated evidence tokens, 80% overlap of five-word shingles relative to the smaller set. | The character/4 estimate includes serialized evidence metadata and list overhead, but is not an exact model tokenizer. Sparse matches, duplicate removal or budget can yield fewer passages. Retrieval/selection does not itself establish usefulness or historical support. |
| Each mode reaches generation and returns correctly resolving source metadata | API tests above stream explicit completion and check passage/citation mapping; BM25 checks URL, dates and locator. All-mode checks compare returned sources with actual generator evidence and ensure no duplicate IDs or ranking scores. Existing citation/unknown-reference tests pass. Desktop and mobile browser smoke suites confirm evidence expansion, source links, streaming, failures and cancellation through the actual frontend/API socket path. The follow-up below verifies a real default-dense preview stream after a cold start. | API tests stub only external embedding/generation HTTP. Browser fixtures use default dense mode and a controlled query vector; BM25/hybrid metadata contracts are verified through the API. Broad real-model answer support is not established by these plumbing/resource checks. |
| Original/resolved query, mode, candidates/ranks and timings available to local diagnostics; production chat text not recorded by default | Explicit `create_app(diagnostics_sink=...)` callback receives the trace. The diagnostics API test checks fields and embedding/dense/BM25/fusion/selection/retrieval/pre-generation timings. `test_no_lexical_match_supplies_no_manufactured_evidence_or_default_logs` verifies no question in captured default logs. Deployed `app = create_app()` has no sink; no diagnostic stream event is emitted. Ranking scores are omitted from generator evidence and source events. | Original and resolved query are identical because query rewriting belongs to #6. Local opt-in diagnostics and evaluation reports deliberately contain questions. Timings cover retrieval and pre-generation work, not generator latency. |
| Fixed-corpus API/evaluation checks demonstrate specific-term and paraphrased-query behavior without duplicating the formula | `backend/tests/test_hybrid_chat.py` exercises uppercase/punctuated `SPORTS!`, a paraphrase with a controlled semantic vector and fusion of divergent rankings. `backend/tests/test_evaluate_retrieval.py` checks all three mode reports, lexical miss reporting and rejection of mismatched cached questions. [comparison.json](comparison.json) captures all candidates/ranks and selected passages for 23 existing development questions on the committed real corpus. | Synthetic semantic vectors demonstrate orchestration, not embedding-model quality. Real-corpus cached vectors give a bounded development observation; relevance labels are source-level and incomplete. |
| Dense-only retained; reproducible comparison documented; final choice deferred | [README](../../../README.md#retrieval-comparisons-and-local-diagnostics) documents environment settings, single-mode operation, a local diagnostics launch and comparison reproduction. [query-vectors.json](query-vectors.json) contains the existing 23 real cached query embeddings; questions and relevance labels stay in [the original case file](../issue-4-nas/batch-003-retrieval-cases.json). Dense remains the default. | These observations do not select a final deployed mode. Final development/held-out evaluation and answer comparison remain in #8. |

## Fixed real-corpus observation

Artifact SHA256: `3a5f53e5c0db0859369cdbfd084f94a740371b5e370c7d4ac812e41675dc4347`, 302 passages / 272 sources, 10,620,786 bytes. Cases SHA256: `a49df70238e5d61418628106ba72660ac2c7293d66236daf165c76bda1f4aee2`. Cached query-vector SHA256: `8cf1bde6a3854bb826cfcc82a4b5e60ba6c30eca83593197a84e75bd25faf005`. The reused questions/labels were prepared for issue #4, before this retrieval comparison; they are development cases, not held out. Embeddings use `openai/text-embedding-3-small`, 1,536 dimensions.

Metrics use the selected generation context (first five after overlap/budget selection). A hit requires at least one selected passage from a known relevant source. MRR uses the first such passage. This does not measure exhaustive passage recall, all required sources for multi-source questions, citation support or answer quality.

| Mode | Known-source hit@5 | Known-source MRR@5 | Warm retrieval median / p95 |
| --- | --- | --- | --- |
| Dense | 23/23 | 0.9565 | 11.22 / 11.73 ms |
| BM25 | 18/23 | 0.7101 | 0.52 / 0.66 ms |
| Hybrid | 23/23 | 0.9072 | 11.55 / 12.22 ms |

Hybrid did not improve this metric over dense. BM25 misses: `economics`, `confucian-reciprocity`, `precis`, `html-policy-reversal`, `html-boom-advice`. Full identities, ranks and selected contexts appear in the report. Timings use ten repetitions per case, local warm retrieval/selection with cached vectors and no network/generation; these are not deployment cold starts or end-to-end response times. No defaults were tuned to improve these scores.

Reproduce from the repository root:

```bash
uv run --no-env-file --directory backend python evaluate_retrieval.py \
  --cases ../docs/evidence/issue-4-nas/batch-003-retrieval-cases.json \
  --query-vectors ../docs/evidence/issue-5/query-vectors.json \
  --output /tmp/issue-5-comparison.json --repeat 10
```

Input/artifact hashes and rankings should reproduce with the same settings; timings vary. No credentials, new embeddings or index rebuild are required. Use `--modes dense` or set the documented `RETRIEVAL_*` environment variables for controlled comparisons.

## Verification

- Full backend suite: **72 passed**, including 13 new API/evaluation checks. The existing Starlette/TestClient deprecation warning remains.
- Strict mypy: **15 source files passed**, including retrieval and evaluation modules, also added to CI.
- Frontend TypeScript check and production webpack build passed.
- Desktop browser smoke: **5 passed**; mobile browser smoke: **5 passed**, default dense mode and local provider fixtures. The Stop check produces a Next.js cancellation `ECONNRESET` console message while correctly marking the response incomplete.
- Build initially failed in the sandbox because Next.js's TypeScript subprocess returned empty captured stdout. The direct compiler configuration worked, and the unchanged build passed outside the sandbox. Browser suites also ran outside the sandbox with the existing `/tmp/lky-playwright` Chromium installation.
- `git diff --check` passed. Existing untracked domain/planning/search files and local `challenge3.md` are excluded from the ticket commit.

Paid real-model answer comparisons across modes and held-out quality remain in #8; final production deployment and load/budget checks remain in #9. The specific merge blocker concerning cold initialization and memory with the new lexical statistics is resolved by the protected-preview verification below. This ticket's deterministic API checks and cached retrieval comparisons consume no provider credit.

## Implementation review

The implement skill's two independent review agents inspected the committed change (`0719174`) against updated main `dc81911`.

**Standards:** no documented-standard violations. One minor judgment-call duplication: candidate and fused-ranking diagnostic serialization repeated the same fields and one-based enumeration. The follow-up uses one shared serializer, preserving the trace schema. Full backend suite passed again (**72 tests**), and strict mypy again passed **15 files** after that change.

**Spec:** no findings. All seven criteria have implementation and supporting API/evaluation evidence; configurable limits are consistent with the explicit tunable-development-default wording. No missing requirement, incorrect implementation or scope creep was identified.

Review totals: **Standards 0 hard violations, 1 minor suggestion resolved; Spec 0 findings**.

## Deployed cold-start and memory verification

**Passed:** a real frontend-originated chat at runtime commit `7c51ad969171232855bae96b99b79490aaf297b5` loaded the complete corpus plus BM25/overlap statistics after a platform-confirmed cold start, streamed progressively, and completed successfully. This follow-up changes evidence only; it does not modify application/runtime code or the corpus.

| Observation | Measured evidence |
| --- | --- |
| API preview | `dpl_Gn6uqYUSHHfht8Pwzin9sbsu2XCc`, `lky-chatbot-hp89e0t4q-vincent-oeis-projects.vercel.app` |
| Frontend preview | `dpl_HSv3vDU9Wkft4ZJS8e8ZUj1uxXot`, `lky-chatbot-g8fkrldy4-vincent-oeis-projects.vercel.app` |
| Matched API request | `8x4x2-1796373936172-695ae39c818d`, timestamp `2026-12-04T08:45:36.172Z` |
| Platform classification | `cold`, HTTP 200, `streaming_func`, Python 3.12, no platform error |
| Cold initialization | **1,186 ms** |
| Peak / allocated memory | **259 / 2,048 MB**, **1,789 MB** observed headroom |
| Stream | **120 delta events**, one sources event, then `done`, over **54 network chunks** |
| First delta / explicit completion | **5.193 / 7.328 seconds** from the frontend request |
| Loaded corpus | Expected SHA256 `3a5f53e5…`, 302 passages, 10,620,786 bytes, 1,536-dimensional embeddings |
| Verifier | Existing `scripts/check_cold_chat.py`, **`verified_cold: true`, exit 0** |

[cold-chat.json](cold-chat.json) records network arrivals and the exact matching invocation. [deployed-resources.json](deployed-resources.json) adds Vercel's provisioned-memory field, deployment/commit identities, application tree identities and `/health` configuration. Build-machine memory is recorded separately in deployment metadata and is not confused with function memory. The selected mode is the unchanged dense default; every mode constructs the same BM25 statistics and overlap shingles at startup.

[local-resources.json](local-resources.json) compares three fresh index-only Python processes with three loading the same index plus the new statistics. Initializing BM25 and shingles took **23.38–25.48 ms** locally; additional current resident memory in those processes was **3,328–4,480 KiB**. Peak RSS was around 94,560–94,692 KiB, dominated by the index loader's transient allocation; a flat high-water mark does not mean the lexical index uses no memory. The report includes the worker code (`MODE` is substituted with `False`/`True`) for reproduction from `backend/`. These local observations are separate from the actual deployed 259 MB peak and 1,186 ms cold initialization.

The previews had no issue-5 branch-specific configuration before this follow-up. Sensitive variables now scope the existing capped provider key, a separate API token, mode and demo controls to this branch's Preview environment. Dedicated Vercel automation credentials were created using the [documented API](https://vercel.com/docs/rest-api/projects/update-protection-bypass-for-automation); these platform credentials apply project-wide. The temporary frontend test credential was revoked and its removal verified. The API server-access credential remains only in the sensitive frontend preview configuration so the protected preview continues to function. Application bearer/password gates remain required. Production variables/routing were not changed, and Fluid compute stayed enabled.

Access checks confirm API requests without the bearer token return 401, frontend requests without the demo password return 401, and an anonymous client without platform authentication is redirected to Vercel SSO. No credential values, provider bodies or generated answer text appear in these resource captures. No additional human check is necessary for this machine-verifiable resource gate; historical answer support remains a separate evaluation.

To reproduce, explicitly configure a protected API/frontend preview and a temporary frontend automation credential as described above, check the provider budget, and run from the repository root with credentials in the ignored root `.env` and `SMOKE_PROTECTION_BYPASS` supplied securely:

```bash
npm_config_cache=/tmp/lky-npm-cache \
uv run --directory backend --env-file ../.env python ../scripts/check_cold_chat.py \
  --deployment <fresh-api-preview-deployment-id> \
  --frontend <configured-frontend-preview-url> \
  --expected-index 3a5f53e5c0db0859369cdbfd084f94a740371b5e370c7d4ac812e41675dc4347 \
  --question "What economic priorities did Lee emphasize to Carter in October 1977? Answer in two sentences and cite the record." \
  --output /tmp/issue-5-cold-chat.json
```

Do not call API `/health` before the first chat when verifying cold initialization. A hot/prewarmed invocation fails the verifier; it never retries paid requests to manufacture cold evidence. Read the matching invocation's `peakMemoryMb`, `provisionedMemoryMb` and `errorCode` with `vercel logs function-invocations --deployment <id> --query 'requestId:"<exact-api-request-id>"' --json`. Revoke the temporary frontend test credential afterward.

[cold-budget.json](cold-budget.json) records the single initiated live chat and the provider's before/after observations, with the $4 reviewer reserve intact. After accounting advanced, observed usage increased **$0.01266796**, leaving **$7.88766071** of the capped allowance. Provider accounting can lag; this is an observed increment, not a final invoice. This establishes the controlled preview resource/streaming path, not a production cold-start frequency, latency distribution, concurrency/load guarantee or model-quality score. There is no observed resource failure requiring an application change.

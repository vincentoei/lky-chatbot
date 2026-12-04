# Issue #5: BM25 and reciprocal rank fusion

Implemented on `feat/issue-5-bm25-rrf` from updated main `dc819115d335060877108997a10e60d30a647335`. Scope: [issue #5](https://github.com/vincentoei/lky-chatbot/issues/5); current-chat rewriting, held-out evaluation and deployment remain separate work. The corpus artifact and generator/prompt are unchanged. No provider calls, source acquisition or paid embedding/generation runs were made for this ticket.

## Acceptance evidence

| Criterion | Evidence | Limits |
| --- | --- | --- |
| BM25 uses the same stable passages; dense/BM25/hybrid selectable in server and evaluation configuration | `backend/retrieval.py` builds lexical statistics directly from `DenseIndex.passages`. `RETRIEVAL_MODE` selects the API path; `/health` reports configuration. `backend/evaluate_retrieval.py --modes` compares the same artifact without rebuilding it. API tests `test_bm25_specific_term_reaches_generator_and_resolves_evidence` and `test_semantic_and_fused_candidates_reach_the_same_complete_chat_path` pass. | Lexical statistics and overlap shingles are constructed once in memory at startup from the prebuilt artifact text. No separately persisted BM25 artifact is needed. |
| Equal-weight RRF, passage identity merge, one-based ranks, constant 60, up to 20 candidates per retriever | `test_local_diagnostics_explain_fusion_without_exposing_scores_to_visitors` checks the literal worked-example result `0.031778058007566206` for the same passage at dense rank 5 / lexical rank 1 and verifies identity deduplication. `test_default_candidate_cap_and_context_limit_are_independent` checks 20 candidates in each list with ranks 1–20 and five selected passages. | Settings remain tunable; ranking scores establish ordering, never evidence confidence. Tests do not reproduce the fusion formula. |
| Remove heavy overlap and bound generation context to approximately 4–6 useful passages within budget | `test_context_removes_heavy_overlap_and_fills_from_later_candidates` checks five passages after discarding a near-duplicate. `test_context_budget_skips_oversized_passage_without_truncating_evidence` checks a reduced budget, an oversized leading passage and intact selected texts. Defaults: five passages, 4,000 estimated evidence tokens, 80% overlap of five-word shingles relative to the smaller set. | The character/4 estimate includes serialized evidence metadata and list overhead, but is not an exact model tokenizer. Sparse matches, duplicate removal or budget can yield fewer passages. Retrieval/selection does not itself establish usefulness or historical support. |
| Each mode reaches generation and returns correctly resolving source metadata | API tests above stream explicit completion and check passage/citation mapping; BM25 checks URL, dates and locator. All-mode checks compare returned sources with actual generator evidence and ensure no duplicate IDs or ranking scores. Existing citation/unknown-reference tests pass. Desktop and mobile browser smoke suites confirm evidence expansion, source links, streaming, failures and cancellation through the actual frontend/API socket path. | API tests stub only external embedding/generation HTTP. Browser fixtures use default dense mode and a controlled query vector; BM25/hybrid metadata contracts are verified through the API. Real-model answer support and deployed behavior were not newly verified. |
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

Unverified here: paid real-model answer comparisons across modes, production/deployment cold start with the added in-memory lexical statistics, and held-out quality. Those checks require their own budget/deployment/evaluation work (#8/#9); this ticket's deterministic API checks and cached real-corpus retrieval comparisons consume no provider credit.

## Implementation review

The implement skill's two independent review agents inspected the committed change (`0719174`) against updated main `dc81911`.

**Standards:** no documented-standard violations. One minor judgment-call duplication: candidate and fused-ranking diagnostic serialization repeated the same fields and one-based enumeration. The follow-up uses one shared serializer, preserving the trace schema. Full backend suite passed again (**72 tests**), and strict mypy again passed **15 files** after that change.

**Spec:** no findings. All seven criteria have implementation and supporting API/evaluation evidence; configurable limits are consistent with the explicit tunable-development-default wording. No missing requirement, incorrect implementation or scope creep was identified.

Review totals: **Standards 0 hard violations, 1 minor suggestion resolved; Spec 0 findings**.

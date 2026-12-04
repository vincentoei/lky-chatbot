# Issue #6 acceptance evidence

Scope: [Answer follow-ups using bounded current-chat context](https://github.com/vincentoei/lky-chatbot/issues/6).
Branch `feat/issue-6-current-chat` starts at updated main `954f45b` (merged issue #5).
No corpus, ranking, deployment, or other-ticket changes. Existing untracked local
planning/domain documents and metadata were not added to this work.

## Acceptance criteria

| Criterion | Evidence | Limits |
| --- | --- | --- |
| Browser sends recent user/assistant exchanges from memory; refresh resets | `frontend/tests/smoke.spec.ts`: “current chat sends completed exchanges and refresh clears context” observes outgoing requests through Next.js and the real FastAPI server. The second request includes the first completed question/answer; a request after reload sends `history: []`. React state/refs only; no browser storage or API conversation store. | Local production build with a deterministic provider, not a deployed check. |
| Token budget and approximately six turns; original question and recent context preserved | `test_history_is_bounded_before_both_provider_calls` submits nine turns, multi-byte text, and an 8,000-character answer; observes the same bounded recent context at resolver/generator and the unchanged current question. Browser test sends nine questions, observes six prior exchanges at the eighth request and checks the serialized byte budget. | Conservative 6,000 UTF-8-byte/token ceiling includes JSON framing. Large answers reduce retained turns; newest answer can be explicitly truncated. A prior question that cannot fit is dropped, never rewritten into a fragment. |
| Standalone retrieval query for referential follow-ups; configurable bounded provider use | `test_referential_followup_resolves_before_real_dense_retrieval` checks configured resolver model, resolved embedding input, real cosine ranking, and returned defence passage/citation. Resolver has one attempt, 256 output tokens, six-second total deadline, no fallback providers. Five failure cases verify no retries or downstream paid calls. Live trace records the actual resolution. | The gate is an English heuristic, not a general reference detector; implicit references can be missed and some pronouns can cause unnecessary calls. Ambiguous referents are not guaranteed to be resolved correctly. |
| Self-contained questions avoid rewrites; new topic retrieves on its own | Seven new-topic API cases cover schools, “Explain education policy,” an “Is it true that” question, explicit “New topic,” the self-contained “Singapore and its economy,” and two standalone questions containing “also”/“still.” Stubs reject rewrite calls and require the exact current query at embeddings. Actual dense retrieval returns the education fixture instead of the preceding defence topic. | Deterministic embedding semantics; this proves routing/query isolation, not general retrieval accuracy. Recent history remains available to generation, under instructions to follow the new question. |
| Deterministic API behavior with actual retrieval | `backend/tests/test_current_chat.py`: 23 cases cover follow-up resolution, new topics, both history bounds, invalid history, and resolver errors. Only OpenRouter HTTP is stubbed; FastAPI validation, history selection, orchestration, dense index search, source mapping and streaming run for real. | Synthetic fixed corpus checks plumbing, not historical quality. |
| Browser multi-turn/reset; inspect one real follow-up | Desktop/mobile smoke results and screenshots below. [Live record](live-followup.json) contains two real-model turns, original/resolved queries, selected passages, cited evidence, completion events, model/index configuration and provider budget snapshots. Human-style source inspection is recorded below. | One local development conversation, not held-out evaluation, broad accuracy evidence or a deployed test. |
| Preserve evidence/citations; works with dense retrieval | Follow-up API test explicitly selects dense retrieval and checks returned passage identity/citation. Existing citation/error/evidence-boundary tests pass. Browser checks open the earlier answer’s own evidence and verify distinct DOM identities; existing tests still check unknown references remain unlinked. Live example uses dense retrieval alone. | Server-owned citation identity proves structure, not semantic entailment. No changes to the corpus or retrieval algorithm. |

## Verification

- Backend: `cd backend && .venv/bin/python -m pytest -q` — **95 passed**, one existing Starlette/httpx deprecation warning.
- Mypy: all 16 Python modules from CI, including `conversation.py` — **passed**.
- Frontend: `npm --prefix frontend run typecheck` and `npm --prefix frontend run build` — **passed**.
- Browser: production Next.js plus real FastAPI socket server and delayed HTTP provider fixture; matching Playwright Chromium installed under `/tmp/lky-playwright`. **7/7 passed on desktop and 7/7 on mobile**. [Desktop screenshot](current-chat-desktop.png), [mobile screenshot](current-chat-mobile.png). Both renders were inspected: readable controls and answers, earlier-chat disclosure, distinct evidence controls, no horizontal overflow.
- `git diff --check` — **passed**.

FastAPI's test client stalled under the restricted sandbox; running the same checks
outside it succeeded. The sandboxed Next.js build could not read its TypeScript
subprocess output; the outside-sandbox build passed. The configured Chrome binary
was unavailable, and the default cached Chromium version did not match Playwright;
the matching Chromium installation was used. These were environment failures,
not claimed application-test successes. The backend follow-up test was first red
with HTTP 422; the standalone “Explain education policy” case exposed an overly
broad rewrite gate and passed after narrowing it. Initial browser red/green evidence is
not claimed: browser setup failed before the initial assertion could execute. The
later archived-limit regression did execute and fail before its fix, then passed.
Final browser runs logged a Next.js `ECONNRESET` during aborted/rejected requests;
all assertions passed and the server continued serving subsequent requests.

## One real follow-up, manually inspected

First question: “What economic priorities did Lee emphasize to Carter in October
1977? Answer briefly with evidence.” Follow-up: “Would that approach work in Indonesia?”

The resolver preserved Indonesia and expanded the prior topic to economic growth,
equitable distribution, outside economic support and a U.S. economic presence.
The generator received the original follow-up and the first exchange. It returned
“Historical basis” followed by “Extrapolation,” explicitly saying the record does
not document Lee’s opinion on the particular Indonesia scenario.

I compared both answers with their saved cited passages from the 7 October 1977
U.S. memorandum. Growth, more equitable distribution, investment/trade, confidence,
and continued U.S. strategic/economic presence are supported by paragraphs 3–7.
The first answer's citations E1/E3 became E1/E2 in the follow-up, correctly using
fresh retrieval identities. All cited IDs exist, both responses ended with `stop`,
and the extrapolation section has no citation markers.

Limitations: the initial answer uses short quotations from reported speech; these
should be read as the memorandum’s wording, not a verified verbatim recording of
Lee. The follow-up correctly labels its source as a memorandum. Its assertions
about Indonesia’s administrative difficulty and suggested policies are interpretive
and were not independently verified. “The formula is sound” is stronger advice
than this historical evidence can validate; it remains explicitly extrapolation,
not a documented Lee position. No broader quality conclusion follows from this run.

Configuration: generator `openai/gpt-5.4`, resolver `openai/gpt-4.1-mini`, embedding
`openai/text-embedding-3-small`, dense retrieval, prompt `current-chat-v1`. Current
pricing was checked through OpenRouter’s model catalogue before the run, with the
returned prices saved in the live record. Reference pages: [resolver](https://openrouter.ai/openai/gpt-4.1-mini),
[generator](https://openrouter.ai/openai/gpt-5.4).

Provider key usage moved from **$2.11233929** to **$2.14375107** after accounting
settled: **$0.03141178 observed incremental usage** for this run. Remaining key
allowance was **$7.85624893**, above the $4 reviewer reserve. Immediate after-run
usage had not yet updated; both snapshots are retained. This is an observed key
usage delta, not a billing guarantee or independent project-wide ledger.

## Remaining unverified

No issue #6 deployment or cold-start check was requested or performed. Broad
reference-resolution accuracy, real-model topic switching over long conversations,
and general citation support remain unevaluated. The deterministic cases and one
source-inspected development example satisfy the narrow checks without claiming
those wider results.

## Standards review

One P2 finding: earlier answers discarded the output-limit state, removing the
only truncation warning after the next question. This violated README's visible
`length` finish contract and DESIGN.md's recognizable status requirement. Fixed
by retaining `limited` in each archived answer and rendering its status. The new
browser regression failed before the fix because the notice was absent.

No additional actionable baseline smell or documented violation was reported.
Cross-language history bounding duplication was judged appropriate at the browser
and API trust boundaries.

## Spec review

Two P2 findings:

1. “Resolve ambiguous referential follow-ups … when necessary”: ordinary variants
   “Would that have worked in Indonesia?” and “Could the same approach work in
   Indonesia?” bypassed resolution. Added auxiliary/demonstrative and same-approach
   recognition, with both variants exercising actual dense retrieval in API tests.
2. “Self-contained questions do not incur unnecessary rewrite calls”: “What did
   Lee say about Singapore and its economy?” unnecessarily invoked the resolver.
   The gate now recognizes a possessive coordinated with a named antecedent in
   the current question. The API regression rejects any rewrite call for this case.

All three API regressions failed before the fix and passed afterward. No material
scope creep was reported. The remaining criteria were supported by implementation
and recorded evidence. These fixes do not turn the heuristic into a universal
reference detector; the limitations above still apply.

Review totals: Standards **1 finding, addressed** (lost limit warning); Spec **2
findings, addressed** (missed follow-ups and unnecessary rewrite).

Both independent reviewers rechecked their specific findings after the fixes and
confirmed them addressed, with no further findings in that targeted recheck.

## Merge-blocker follow-up

The merge gate reproduced “Does that also apply in Indonesia?” reaching embeddings
unchanged with zero resolver calls. API regressions also exposed the same failure
for “Would that still work in Indonesia?” and “Would that really have worked in
Indonesia?”: **3 failed, 18 passed before the fix**. The common cause was requiring
the reference predicate to immediately follow the demonstrative.

The detector now permits intervening adverbs/modifiers without changing the
original question passed to the resolver or generator. Seven referential forms
exercise resolved-query embeddings, actual dense retrieval and returned citations;
seven standalone questions reject any unnecessary resolver call, including explicit
subjects with “still” and relative clauses with “also.” The complete backend suite
passes **95 tests**; Python typechecking and `git diff --check` pass. This is a
backend-only fix; final PR CI reruns the frontend build and both browser suites.

The previous PR head `5192ccc` passed GitHub CI run `47305253944`. That result is
historical evidence only; merging requires fresh checks on the final pushed head.
The source inspection above was performed by the agent. No separate human sign-off
is claimed, and no repository rule requires one. The scope remains the issue's
narrow development checks, not proof of universal reference-resolution accuracy.

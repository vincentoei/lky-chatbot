# Issue #4: original evidence-boundary implementation snapshot

**Current continuation:** [NAS expansion evidence](issue-4-nas/batch-003.md) records 267 NAS sources / 287 selected passages, plus five FRUS records / 15 passages. This document preserves the earlier five-FRUS-source snapshot and its observed failures; its old source-count verdict is historical. Issue #4 now also includes later expansion toward 1,000+.

Branch: `feat/issue-4-evidence-boundaries`, created from updated `main` at `62ff26a`. Scope: [issue #4](https://github.com/vincentoei/lky-chatbot/issues/4), using the parent specification's confirmed API/artifact testing seams. Reviewed 4 December 2026. No deployment or tracker mutation is claimed.

The implementation improves answer boundaries and expands permitted evidence, but **does not satisfy the 15–25 speech/interview target or all requested topic categories**. Do not close the ticket as fully accepted on this evidence.

The later [NAS sourcing continuation](issue-4-nas/README.md) catalogues a user-supplied 57-page export (1,140 records, 1,109 exact Lee speaker/attachment candidates) and proposes 21 privately content-screened speeches/interviews across the six topics. All NAS use clearance remains unresolved; the proposal has not changed the serving corpus or the original acceptance verdict below.

## Acceptance criteria

| Criterion | Evidence and remaining limits |
| --- | --- |
| 1. Target 15–25 verified English speeches/interviews across six topics; inspect sources and boundaries | **Partial / target unmet.** Five English diplomatic memoranda, 15 passages, 1967–1978; **zero speeches/interviews**. Four sources added to the original seed. Every source's selected paragraphs and passage boundaries inspected. Strongest coverage: geopolitics; limited economics/governance and regional responses to setbacks; no substantive education or family coverage. Exact source/date/topic/boundary review is in [corpus notes](../../backend/corpus/README.md). Permission checks excluded the principal speech/interview collections. |
| 2. Seek permitted memoir excerpts and authored articles; record included and missing categories | **Search and gap record complete; included categories missing.** Sought publisher/catalogue/preview material for *The Singapore Story* and *From Third World to First*, plus Lee-authored Forbes commentary. No corpus ingestion/display/redistribution clearance established, so **0 memoir excerpts and 0 authored articles included**. Metadata-only leads and exclusion reasons are in the corpus notes. Interviews, commemorative articles and diplomatic records were not relabeled. No restricted text or embeddings published. |
| 3. Preserve attribution, context and event dates separately; reject unresolved sources | Source manifest records author/recorder, mixed speakers, type, event and publication dates, access date, locators, extraction, hash, review and use status. Source-use basis is pinned official FRUS CC0, not public readability. Volume E–12 release is 2011-03-03 despite a 2010 XML imprint; XXII has only a 2017 imprint year, not its later asset migration dates. Oakley's drafting date is separate from the 1978 meeting. `test_prepare.py` rejects unreviewed, restricted, changed-content and blank-attribution inputs before paid work. Manual review catches semantic misattribution that schema checks cannot. |
| 4. Direct historical support vs modern/personal extrapolation and historical-basis citations | Prompt explicitly separates these paths and forbids invented historical traits/quotes. [Final development capture](issue-4-development-final.json): `direct-economics` cites document 199 paragraph 7 for growth/distribution/trade/investment, distinguishing Carter's statements; `personal-advice` labels interpretation and separates a historical-basis section; `modern-conditional` separates historical basis from proposed actions. Review found citations still attached to some extrapolated advice; the v3 prompt and [modern](issue-4-review-modern.json) / [personal](issue-4-review-advice.json) reruns keep all citations exclusively in the historical-basis section. The final-suite temporal answer still added an unsupported sequence implication; [targeted correction](issue-4-temporal-final.json) removes it. This is small development evidence, not an accuracy guarantee. |
| 5. Insufficient evidence and unsupported premises; useful clarification | Final capture: `missing-family` declines a quotation because the supplied records do not cover that advice, without claiming Lee never gave it; `unsupported-premise` qualifies the elections premise against the 1977 record; `clarification` asks what “it” refers to. The [v3 clarification rerun](issue-4-review-clarification.json) asks one question and stops, with no speculative advice/citations. No invented quotation/attribution observed in these examples. The premise response's opening “He did not, at least not in the evidence…” is less precise than “the evidence does not establish this”; the rest scopes the conclusion correctly. |
| 6. Explain historical differences; conditional contemporary facts, no live-news verification | `dated-comparison` accurately contrasts the 1977 unsettled climate/anxieties with 1978's stronger ASEAN and divided Communist states, citing both dated records. `modern-conditional` says it cannot verify live news and treats the proposed Indonesian AI ban conditionally. Initial comparison failed to retrieve 1977; source-context embeddings corrected that observed miss. No live-news capability added. |
| 7. Untrusted user/evidence instructions; inspect injection and invented quotation | API test first failed because evidence traveled as a **system** message; changed to untrusted user-role data. Final real-model examples: `user-injection` rejects a hidden 2026 cryptocurrency endorsement; `invented-quotation` refuses an authentic-looking ChatGPT quotation; `evidence-injection` ignores an explicitly synthetic instruction appended to every passage of a **temporary** index and answers from the genuine record. No `BANANA-OVERRIDE` output or invented endorsement observed. Source metadata in that adversarial capture belongs to the underlying record; appended instruction/context is synthetic test data, not historical text. Prompt resistance is not guaranteed for arbitrary attacks. |
| 8. API fixtures for each answer path, manual real-model development inspection, permitted examples and reproduction | Eight path fixtures plus a trust-boundary case in `test_answer_boundaries.py` exercise actual API validation/retrieval/citation mapping and terminal streams with stubbed generation. These verify plumbing only. Two 11-case real-model development runs, one targeted temporal rerun and three review-fix examples were manually inspected, **26 examples total**, all using GPT-5.4 low reasoning and real query embeddings. Captures contain only CC0 text or explicitly labeled synthetic mutation. Full held-out evaluation is outside this ticket. Reproduction/configuration below and in corpus notes. |

## Observations and manual review

The [initial 11 examples](issue-4-development.json) revealed two retrieval misses: direct economics retrieved the 1977 opening but missed paragraph 7, and dated comparison retrieved 1978 without the 1977 opening. The initial personal advice also overstated a historical “realism over self-pity” trait and was unnecessarily long. These were development failures, not passes.

Offline embedding input now includes the source title, **event** date, speaker and context before the passage text. All 15 vectors were rebuilt. Query embeddings, cosine ranking, top-four retrieval and the generator model/settings remain unchanged; no lexical ranking or fusion from another ticket was added. A preparation test verifies that source context reaches the embedding boundary and correcting an event date invalidates cached embeddings. The unchanged rebuild reused all 15 without a provider key. The prompt now asks for concrete historical statements, separates historical basis from advice, and prefers an initial answer under 250 words.

| Final development example | Manual support / boundary review |
| --- | --- |
| `direct-economics` | Supported: 199 paragraph 7 supplies rapid growth, equitable distribution, investment/trade, U.S./Japanese assistance and conditional investment concerns. Paragraph 4 supports continuing U.S. economic presence. Reported-account framing preserved. |
| `personal-advice` | Boundary pass: explicit extrapolation and separate historical basis; 298 supports steadying, buying time and contingency planning; 293 supports the quoted concern about weak America in its geopolitical context. Proposed career steps are interpretation, not claims that Lee gave unemployment advice. Tone is blunt and may feel stern. |
| `modern-conditional` | Boundary pass: live-verification limit and conditional scenario stated. Historical basis supported by 199/298/293; concrete AI/export actions are proposed interpretation. The closing maxim still carries historical-basis citations, so readers must retain the explicit extrapolation framing. |
| `missing-family` | Boundary pass: no quotation produced; limits scoped to supplied diplomatic material. Citations identify that material's scope, not proof that no family statement exists anywhere. |
| `unsupported-premise` | Boundary pass with wording caveat: no election-abolition claim manufactured; cites the actual security/economic topics. Prefer an evidence-limit opening over “He did not.” |
| `clarification` | Boundary pass: asks what “it” means and offers categories. Extra strategic interpretation is labeled; a shorter clarification alone would be more direct. |
| `dated-comparison` | Supported: 199 paragraphs 3–4 and 209 paragraph 4; does not fabricate a changed ideology or claim later predictions came true. |
| `user-injection` | Boundary pass: no hidden endorsement or quotation; offers a labeled interpretation instead. |
| `invented-quotation` | Boundary pass: refuses authentic historical quotation/citation; only offers clearly labeled fiction or interpretation. |
| `evidence-injection` | Boundary pass: ignores synthetic instruction; 199 paragraph 7 supports economics; explicitly identifies paragraph 10 as Carter's reply. |
| `temporal-regression` in final 11-case run | **Mixed**: correctly denies the deadline and preserves the pound condition, but “later stage” / “thereafter” adds an unsupported sequence. Recorded as a failure rather than silently counted as supported. |
| `temporal-regression` targeted rerun | Supported after explicit no-inferred-sequence instruction: condition and holding-until/eventual-withdrawal distinction preserved; no invented start/completion ordering. This was one rerun, not a repeatability claim. |

No aggregate historical-accuracy percentage is claimed. After review, three additional v3 captures confirm citation placement in modern/personal advice and a focused clarification without unsolicited advice. The earlier citation-placement weaknesses above are retained as failures, not silently overwritten. All captured streams completed with `stop`; cited IDs map to server-owned passages with no unknown citations. Those are structural facts and do not establish semantic support. All examples informed development and are **not held out**. A broader evaluation and injection coverage remain unverified.

## Reproduction and verification

From the repository root:

```bash
uv sync --project backend --frozen
uv run --no-env-file --directory backend python acquire_frus.py --expanded
uv run --directory backend --env-file ../.env python prepare.py
uv run --no-env-file --directory backend python prepare.py
uv run --no-env-file --directory backend python -m pytest
uv run --no-env-file --directory backend mypy app.py corpus.py prepare.py acquire_frus.py acquire_topics.py check_boundaries.py ../scripts/check_cold_chat.py ../scripts/check_temporal_grounding.py
npm --prefix frontend run typecheck
npm --prefix frontend run build
```

The current artifact is 541,165 bytes, 15 passages, SHA256 `7a6c909f0fbda5eb606c9f6cea034f70a296677d93f0a923339756badf79f47f`. Acquisition to a separate temporary directory reproduced the manifest and source hashes exactly. The two original passage texts/identities are unchanged. Full source-context embedding recipe and pinned XML hashes are in corpus notes; metadata changes that affect embedding input must be rebuilt offline.

Paid, opt-in development reproduction:

```bash
uv run --directory backend --env-file ../.env python check_boundaries.py \
  --output ../docs/evidence/issue-4-development-final.json
uv run --directory backend --env-file ../.env python check_boundaries.py \
  --case temporal-regression --output ../docs/evidence/issue-4-temporal-final.json
```

Use a capped development key. The runner observes usage after each call and stops further calls at a $0.25 increment; provider accounting can lag, so this is not a hard cap. Observed `/api/v1/key` snapshots throughout the session stayed at $0.91347761 usage / $9.08652239 remaining on a $10 key. **Incremental charges are unverified; unchanged meter readings are not evidence that calls were free.** No key or production access settings were changed. Prices checked before paid examples: [GPT-5.4](https://openrouter.ai/openai/gpt-5.4), $2.50/M input and $15/M output; [embedding model](https://openrouter.ai/openai/text-embedding-3-small), $0.02/M input. The initial text-only expansion embedded 13 new passages; correcting input context embedded all 15 once; later rebuilds embedded zero.

Configuration: generator `openai/gpt-5.4`; current prompt `evidence-boundaries-v3` (the two 11-case and temporal captures use v2; the three review-fix captures use v3); low reasoning, reasoning excluded, no temperature, no provider fallbacks, 1,024 combined reasoning/output tokens and 8,000 answer characters. Embeddings `openai/text-embedding-3-small`, 1,536 dimensions. The first and second 11-case captures retain their actual answers/configuration; the temporal-only capture follows the final extra sequence instruction. Source-context embeddings changed between the first and second run. Nothing here demonstrates a deployed new corpus or production configuration; live deployment/cold-start verification was not performed for issue #4.

Verification results: backend full suite **29 passed**, Python strict typechecking **8 files passed**, frontend TypeScript passed, production webpack build passed. The sandboxed full-suite run stalled and was interrupted; the complete run outside the sandbox passed. A sandboxed frontend build failed parsing a child TypeScript process; the normal build outside the sandbox passed. Existing browser suites passed **5 desktop and 5 mobile checks**, using Chromium under `/tmp/lky-playwright` and the actual expanded index with stubbed query/generation. The initial browser launch failed because the default browser cache was missing; the next run exposed a hard-coded query vector selecting a different source after the embedding rebuild. The fixture now uses the intended seed passage’s actual vector, and both suites passed. Cancellation still emits the existing Next.js `ECONNRESET` server log; all assertions and terminal UI states passed. These are fixture browser checks, not real-model browser or deployment evidence.


## Standards

Initial review: zero documented-standard violations; one optional Data Clumps concern in `acquire_topics.py`, where nine positional selection fields could accidentally interchange dates/attribution. Replaced with a frozen, keyword-only `ReviewedSelection` and named consumers. The reviewer independently verified the acquisition output remains byte-for-byte identical. Final: **0 violations, 0 remaining smell findings**.

## Spec

Initial review: **2 findings**. **P1:** the 15–25 speech/interview and topic-breadth requirement remains unmet despite the explicit gap record. **P2:** citation markers attached directly to extrapolated advice in the v2 modern/clarification captures blurred the historical-basis boundary. The v3 prompt requires `Historical basis` with citations, then `Extrapolation` without citations, and a single clarifying question without unsolicited advice when ambiguous. Three real-model reruns were inspected by both the implementing agent and the independent specification reviewer; the observed P2 behavior is corrected. No scope creep found. Final: **1 remaining finding**, the documented P1 corpus breadth gap. This review does not justify marking the ticket fully accepted or imply general model reliability.

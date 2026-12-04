# Post-evaluation risk correction

**Acceptance update:** the user has completed and endorsed 30 label judgments and 86 answer reviews and accepted the historical category-accounting gap. [Human acceptance](human-review/acceptance.md) retains the actual agent authorship, validated hashes and known diagnostic failures. Earlier pending statements below are historical to their capture/review stage.

This follow-up fixes the observed h10 source-context failure and the evaluation reserve check. Original captures, their configuration freeze and all agent-only quality judgments remain historical. **Human review has not been supplied.** The old h10 is now development case `fix-d20`; it must not be described as untouched held-out evidence after this fix.

## Diagnosis and correction

The recorded resolver rewrite retained the aid/donor-interest topic but dropped January 1971/Commonwealth. The intended passage was present with the expected identity/text, but absent from the saved top-20 candidates, ranking, skipped list and selected context. That rules out a missing source or context-budget pruning as the cause of this failure.

An offline `/chat` regression replays the actual weak resolver response with the two relevant historical passages and deterministic provider embeddings. It initially selected the unrelated 1974 food-aid passage and failed the expected passage-ID assertion. After the fix, the same regression selects the 1971 Commonwealth passage. All external calls in this test are synthetic.

`conversation.py` now asks the resolver to preserve source dates, titles and events from the referenced prior user question. If a rewrite drops the year(s) in the latest dated user question, the server adds that question as retrieval context. It never promotes a prior generated answer into historical evidence. The combined query stays within the existing 2,000-character limit; if it cannot, resolution fails before embedding/generation. Existing self-contained/new-topic API cases now include a dated previous topic and still use their own query.

This guard addresses the observed dated-context loss; it is not a general semantic guarantee for every conversation. The original user question and bounded current chat still reach generation unchanged.

## Real development confirmation

[Six current-code captures](postfix-development-retests.json) cover d19 and fix-d20 in prompt-only, dense and hybrid modes. This is a targeted development check after exposure of old h10, not a complete new 60-answer development pass.

Both real-model RAG rewrites for fix-d20 dropped the 1971 date; the server guard restored the original January 1971/Commonwealth question. Dense selected the expected passage as E2; hybrid selected it as E1. Both cited its sentiment-versus-donor-interests distinction and limited attribution about Indonesia. The dense answer is narrower than the hybrid application and omits the prescribed section headings; human review must judge the boundary/helpfulness rather than treating passage presence as sufficient.

The d19 retests retained the 1975 topic and used the relevant childcare/women's-education passages. Their modern application remains explicitly distinct from the historical basis. These observations establish that the observed source-loss symptom is corrected in the saved retests, not universal model accuracy or a human quality judgment.

## Fresh confirmation protocol

[postfix-cases.json](postfix-cases.json) preserves d01–d19 as development cases, adds exposed h10 as `fix-d20`, and locks ten fresh held-out questions before post-fix generation. The original clarification d20 is outside this updated 30-case set, but its original development capture remains available. [Source-review packet](postfix-source-review.md) includes full label evidence without generated answers or agent grades.

To fit the remaining project budget, the new freeze combines the historical complete three-arm development pass with current three-arm retests for every follow-up or changed/new development case. It permits this reuse only when the code differences are confined to the conversation resolver and evaluation harness; corpus, generator, prompts, embedding configuration, retrieval code and settings must match. Missing, incomplete or mismatched retests are rejected. It retains both capture hashes and labels its historical/current scope explicitly; it does not relabel the old 60 answers as current-code outputs.

The [new freeze](postfix-frozen-configuration.json) precedes the [fresh retrieval](postfix-held-out-retrieval.json) and [20 fresh answer captures](postfix-held-out-answers.json). Prompt-only and frozen dense use the same generator/output budget. No tuning on these fresh held-out cases occurred. Exact outputs remain separate from the original experiment.

## Reconciled reserve protection

The owner reports **$1.86** usage on the earlier $2.50 key and approximately **$3.56** on the current key. The current key is already counted by its exact provider usage; it is not added twice. The shared ledger records **$1.97 prior usage**: $1.87 as a conservative upper bound for the rounded $1.86 figure, plus the $0.10 historical shared-testing allowance. Keeping that allowance may double-count some earlier usage, which is conservative.

Before each next paid request, the evaluator now requires all of:

- The existing key cap, finite usage and $2.90 cumulative evaluation allowance.
- At least $4.10 remaining from the **combined $10 project allowance**, after prior-key usage and current-key cumulative usage.
- At least $4.10 in **actual account credit**, independently of the key allowance.

The $0.10 is a next-request allowance. Provider accounting can lag; these checks do not ring-fence funds against unrelated concurrent account spending. The unchanged $10 project ceiling and $4 reviewer reserve constrain verification even when the account is topped up.

[Read-only reconciliation](budget-reconciliation.json) found $3.4654 account credit despite $6.4394 key allowance. Paid work stopped. After the owner's top-up, the guard observed funded account credit in [postfix-budget-before.json](postfix-budget-before.json). No key limit was raised. Six targeted answers then used about $0.0402 of observed current-key usage.

The earlier per-key totals now have an owner-supplied basis, and all known project-key usage is conservatively counted. **Historical development-versus-embedding category attribution remains unverified**: key totals cannot establish every charge's original planning category, and this record does not retroactively certify all category ceilings. The [original planning allocations](pricing-and-allocations.json) are retained. Exact final provider observations will include aggregate reserve status.

Automatic approval review rejected downloading the production environment and reusing its API key for reconciliation. That route was not executed or retried. Reconciliation instead used the existing local key's metadata endpoints and the owner's usage figures; no production secret was accessed.

## Human review

Follow [human-review/README.md](human-review/README.md). It explains source-label review and provides readable answer/evidence packets with blank, editable JSON worksheets. The review CLI exports those packets without agent grades and refuses to overwrite them. Worksheets identify the human reviewer and retain their exact capture hashes; incomplete judgments remain pending.

A human can review the historical full development comparison, the six current retests and the fresh held-out comparison—86 actual answer captures, including repeated questions. Earlier agent grades are not automatically copied or converted to human judgments. A failed judgment is retained and must be assessed before merge; a high style score cannot offset a fabricated quotation, unsupported attribution or failed boundary.

## Checks before publication

- The source-context API regression failed before the fix, then passed. Current-chat file: **25 passed**.
- Account-reserve regression failed before the fix, then passed; combined-project-limit regression likewise failed before its guard was added.
- Human-packet artifact regression failed before the export command existed, then passed. It checks expected facts, both answer arms, full evidence, provenance and overwrite protection.
- Targeted capture/freeze regressions reject a partial capture posing as a full pass, incomplete current retests, and unrelated serving-code changes.
- Full backend suite: **116 passed**. Strict mypy: **19 modules passed**.
- Browser smoke: **21 desktop + 21 mobile passed** against the corrected backend. The pre-existing Next.js abort/ECONNRESET log appears during deliberate interrupted-request tests; all assertions pass.
- Fresh capture verification: **20/20 complete**, plus **6/6 current development retests**. All frozen source hashes still match. No human sign-off or merge is claimed.

## Independent implementation review

Standards review of `ec602e0..ad8d964`: **no findings**. The changed code, tests and evidence follow the repository's vocabulary, offline-corpus decision, credential handling and budget constraints. No actionable code smell rose above a preference.

Spec review of the same fixed diff: **no new implementation/spec defects or scope creep**. It verified the dated-context regression, six complete current retests, preserved historical development provenance, mandatory three-mode retests for affected/new development cases, and readable packets with truly pending human fields. It distinguished defects from pending source/answer review, fresh confirmation and final latest-head CI. It also retained the unverified historical cost-category distinction instead of treating aggregate key totals as category receipts.

Both reviews were read-only and made no paid calls. They preceded the fresh freeze and held-out generation. The frozen serving/harness code is commit `ad8d964042a5effd048411c2a4478de25eb24438`; later evidence-only commits do not change its hashes.

## Completed fresh confirmation

All **26 new captures** completed with `stop`: six development retests and twenty fresh held-out answers. [postfix-observations.json](postfix-observations.json) records structural checks and source-selection/citation identities separately from human quality judgments. The expected passage is selected and cited for fix-d20 in both RAG arms, and for fresh-h10 in dense. The new held-out query retains May 1977/Asian Labour Summit and uses the correct job-creation passage.

The frozen configuration still matches commit `ad8d964`. There was no later serving or prompt tuning on fresh-h01–fresh-h10. The original 140 captures plus these 26 total **166 captures on 40 unique questions** across the full history; repeated development/follow-up runs are not new independent cases. The current source-label packet contains 20 development and 10 fresh held-out cases.

| Fresh retrieval method | Eligible | Passage hit@5 | MRR@5 | Misses | Local warm median / p95 |
| --- | ---: | ---: | ---: | --- | --- |
| BM25 | 5 | 5/5 | 1.000 | none | 0.52 / 0.65 ms |
| Dense | 5 | 5/5 | 1.000 | none | 11.06 / 11.47 ms |
| Hybrid | 5 | 5/5 | 1.000 | none | 11.68 / 12.21 ms |

These are known-passage metrics on five source-specific questions, after the same bounded context selection; they do not establish exhaustive recall or general answer quality. Query embeddings are cached in [postfix-held-out-vectors.json](postfix-held-out-vectors.json). Development retrieval uses the original twelve questions/vectors and reproduces the same rankings and metrics.

A representative critical observation is retained separately: **fresh-h08 prompt-only** supplies a quoted family rule that is not established by the labeled 1962 political-merger passage, while the dense answer refuses that attribution. Its quotation authenticity must not be assumed. No new human support grades or fabricated-quotation totals are inferred from structural completion or source-ID checks. The blank worksheets preserve that work for the human reviewer.

[Final budget observation](postfix-final-budget.json): current-key usage **$3.81240659**, prior-key/historical upper bound **$1.97**, conservative total project spend **$5.78240659**, leaving **$4.21759341** of the $10 project allowance. Actual account credit is **$8.15286783**. Both exceed the $4 reserve. Additional observed usage for this correction/confirmation is **$0.25177484**; all issue #8 observed usage since the original evaluation ledger began is **$1.66865552**, below its $2.90 ceiling. Accounting may lag; the rounding/history buffers and each-next-request checks remain relevant. No further paid verification is planned.

## Current acceptance status

The observed dated-context loss is corrected with deterministic red/green API evidence and real-model source/citation confirmation. Aggregate known-key accounting is reconciled conservatively using the owner's prior-key figure, and prospective paid runs now check both project allowance and actual account funds. The fresh held-out freeze/comparison is complete and preserves the disclosed development exposure of old h10.

The remaining human work is explicit: review all current source labels, judge the three answer packets using the anchored rubric, and record identity/notes in the blank worksheets. Historical per-category cost attribution remains unverified by aggregate totals; the owner would need category evidence or an explicit acceptance decision about that historical gap. No agent sign-off substitutes for either human judgment. PR #16 and issue #8 remain open until the conditional merge gates are actually satisfied.

## Reproduction

All commands run from the repository root. Offline development retrieval needs no key:

```bash
uv run --no-env-file --directory backend python evaluate_answers.py \
  --cases ../docs/evidence/issue-8/postfix-cases.json retrieval --split development \
  --query-vectors ../docs/evidence/issue-8/development-vectors.json \
  --output /tmp/issue-8-postfix-development-retrieval.json
```

The targeted capture and narrow re-freeze commands retain provenance rather than pretending the entire historical development run used the new code:

```bash
uv run --directory backend --env-file ../.env python evaluate_answers.py \
  --cases ../docs/evidence/issue-8/postfix-cases.json answers --split development \
  --case d19 --case fix-d20 --output /tmp/issue-8-retests.json \
  --ledger ../docs/evidence/issue-8/budget.json --paid
uv run --no-env-file --directory backend python evaluate_answers.py \
  --cases ../docs/evidence/issue-8/postfix-cases.json freeze \
  --development ../docs/evidence/issue-8/development-final-answers.json \
  --prior-cases ../docs/evidence/issue-8/cases.json --retests /tmp/issue-8-retests.json \
  --mode dense --rationale 'Resolver correction; exposed h10 is development; fresh questions unused' \
  --output /tmp/issue-8-postfix-freeze.json
```

The ledger must not be reset. Remaining project allowance may block a paid replay; adding account credit does not increase the project's $10 ceiling. Human review and offline ranking/aggregation need no model calls. For the committed frozen retrieval replay:

```bash
uv run --no-env-file --directory backend python evaluate_answers.py \
  --cases ../docs/evidence/issue-8/postfix-cases.json retrieval --split held-out \
  --freeze ../docs/evidence/issue-8/postfix-frozen-configuration.json \
  --query-vectors ../docs/evidence/issue-8/postfix-held-out-vectors.json \
  --output /tmp/issue-8-postfix-held-out-retrieval.json
```

Use the frozen code revision above if future serving/harness changes cause a fingerprint mismatch. Review packets can be regenerated to a new path with `review_answers.py --answers <capture> --cases <its-case-file> --packet --output <packet.md>`; templates use `--template`. Packet display strips trailing whitespace; the capture hash identifies the original text. Existing packets/worksheets are never overwritten by these commands.

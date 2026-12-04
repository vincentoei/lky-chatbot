# Post-evaluation risk correction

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

Ten fresh held-out cases will compare prompt-only and frozen dense with the same generator/output budget. No fresh held-out tuning is authorized by calling an exposed case untouched. Exact outputs and the new freeze are recorded separately from the original experiment.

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
- Fresh captures are recorded when complete. No human sign-off or merge is claimed.

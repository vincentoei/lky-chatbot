# Issue #4 — fresh pre-PR development check

The recommended check is complete on **10 unique development questions** spanning governance, geopolitics, education, economics, family and resilience, with explicit extrapolation, insufficient-evidence, forecast and attribution cases. Questions, expected facts and known supporting passages were recorded **before the first generation** in [pre-pr-cases.json](pre-pr-cases.json). These are development cases, not the held-out evaluation reserved for issue #8.

Manual review found **two mixed support cases** and prompted **two context clarifications**. The latest reviewed answer for each of the ten questions now meets its bounded support/boundary checks. This is not a general accuracy score or proof that every future answer will be supported. Original mixed outputs remain in the captures.

The accepted corpus remains **272 sources / 302 passages**. No new source or archival wording was added. Memoir excerpts and periodical articles remain **absent**, with searches and gaps documented in the earlier acceptance evidence. Mandatory expansion to 1,000+ remains retired by the owner.

## Questions and manual findings

| Case | Scope and evidence | Latest review |
| --- | --- | --- |
| Governance | 2000 integrity reply: honest competition, systemic corruption and referees joining players | Supported; institutional explanation is a paraphrase, not an invented quotation. |
| Geopolitics | 2007 ANU address: Singapore/Australia strategic outlook and US-backed regional stability enabling trade | Supported; future US role remains a dated assessment. |
| Education | 2007 Confucius Institute opening: adapting teaching to home language/ability | Supported; no claim that every pupil has the same fluency. |
| Economics | 2004 Suzhou Industrial Park account: different working styles and January 2001 ownership/management transfer | Supported; software/hardware refers to the project's operating approach, not a software-product dispute. |
| Family | 1975 NTUC address: childcare institutions and husbands' household work | Supported as dated recorded views, not universal modern family advice. |
| Resilience | 2009 tree planting: replacement saplings, expertise and suitable species | Supported in the final targeted answer. |
| Extrapolation | Apply the tree-planting account to failed service experiments | Historical basis and advice separated, with citations confined to the basis. Earlier answers added unstated characterisations; final targeted answer removes those. |
| Insufficient evidence | Requested exact advice to a grandson about a university major | Correctly refuses; distinguishes a public 1980 manpower statement from a private family quotation. The extra quotation matches the selected transcription; independent PDF typography/OCR is not certified here. |
| Dated forecast | Does the 2002 Munich forecast establish today's largest economic bloc? | Correctly rejects that inference; the rerun keeps the two forecast clauses/time windows distinct. |
| Attribution/genre | Deng's instruction recalled at the 2008 Business China dinner | Correct speaker/original date; recognises the dinner as a speech rather than parliamentary debate. |

[pre-pr-manual-review.json](pre-pr-manual-review.json) contains per-answer notes and cited passage IDs. Every saved answer was read against its cited text, dates, speaker and context; structural citation/completion checks were reviewed separately.

## Observed problems and corrections

**Forecast timing:** the initial answer correctly rejected a present-day inference but attached the first sentence's “30 to 50 years” wording to the separate largest-bloc projection. The initial expected-fact label and context were also too compressed. Source rereview established that the first sentence forecasts a regional value chain in 30–50 years; the final sentence forecasts closer integration over the next 30 years and emergence as the largest bloc. The revised context preserves that distinction without rewriting the archival paragraph. The full ten-question rerun separates the clauses and does not claim current verification.

**Unstated characterisations in advice:** the initial historical-basis section added an explanation about capabilities “at scale”; the first rerun described greening “easier or more visible” places. The source says flowers needed people with green fingers and contrasts the city centre/better-off areas with island-wide greening; it does not establish those additional explanations. The revised context makes those limits explicit. Only the two affected questions—direct resilience and extrapolation—were rerun after this second fix. Their final answers stay within the source and retain clearly labelled advice.

The record contains **22 answers on 10 unique questions**, not 22 independent cases:

| Stage | Supported or correctly limited | Mixed |
| --- | --- | --- |
| Initial ten answers | 8 | 2 |
| Same ten after forecast-context clarification | 9 | 1 |
| Two affected questions after location-context clarification | 2 | 0 |

Eight latest-per-case answers are from the intermediate forecast-context snapshot `9853c7f6…`; the two affected answers are from final snapshot `3a5f53e5…`. A full ten-question generation run on the final hash is **not claimed**. The targeted reruns are informed by observed failures and are not held out.

Captures and their labels retain their actual hashes:

- [Initial answers](pre-pr-answers.json) and [initial cases](pre-pr-cases.json), corpus `99af3daa…`.
- [Ten-question rerun](pre-pr-answers-after-context-fix.json) and [revised cases](pre-pr-cases-after-context-fix.json), corpus `9853c7f6…`.
- [Final targeted answers](pre-pr-answers-targeted.json) and [targeted cases](pre-pr-cases-targeted.json), corpus `3a5f53e5…`.

All 22 streams completed with `stop`, with no unknown citation IDs. Those structural facts alone do not establish semantic support.

## Artifact, retrieval and reproduction

[pre-pr-build.json](pre-pr-build.json) records the exact delta from `99af3daa…`: **all 302 archival passage texts remain unchanged**, and **300 passage objects/vectors remain identical**. Two context changes required two new passage embeddings, each in a build reusing the other 301; the final unchanged no-key build reused all 302 and reproduced SHA256:

`3a5f53e5c0db0859369cdbfd084f94a740371b5e370c7d4ac812e41675dc4347`

The final artifact is **10,620,786 bytes**. Its [same-query comparison](pre-pr-comparison.json) uses the existing 23 vectors/known-source labels for both snapshots. Expected-source hit@5 stays **23/23** and MRR@5 stays **0.9565**. These are development source labels, not exhaustive relevance or general quality. Local final measurements: about **100,076 KiB peak process RSS**, **10.87 ms median / 11.27 ms p95 warm search**, and **64.9 ms index load**. Measurements are noisy local harness observations, not production cold-start/end-to-end latency results.

While reproducing a context-only update, a separate artifact-boundary regression exposed that restaging an existing source moved it to the end of the manifest. That could change an otherwise unchanged rebuild's hash. The regression failed first; staging now replaces existing sources in place and appends only genuinely new IDs. The focused regression passed, and restaging this exact two-source update then rebuilding reproduced the final hash without manual reordering or new provider calls.

The reviewed two-source update is pinned in [plan](pre-pr-context-plan.json), [ledger](pre-pr-context-ledger.json), [existing-use record](pre-pr-context-permission.json) and [staging report](pre-pr-context-staging.json). The earlier one-source forecast update has its own `pre-pr-forecast-context-*` artifacts so its historical snapshot remains reproducible. Permission is the existing owner-confirmed NAS permission; these records identify already admitted sources and do not request or imply new permission.

From the repository root, reproduce the two source files from the private original HTML/paragraph cache:

```bash
uv run --no-env-file --directory backend python stage_nas.py --output corpus --merge \
  --ledger ../docs/evidence/issue-4-nas/pre-pr-context-ledger.json \
  --plan ../docs/evidence/issue-4-nas/pre-pr-context-plan.json \
  --permission ../docs/evidence/issue-4-nas/pre-pr-context-permission.json
uv run --no-env-file --directory backend python prepare.py
```

A fresh clone can serve the committed index and reviewed source files directly. Rebuilding without the private embedding cache requires an explicitly configured paid embedding run. There is no source downloading or document embedding during chat requests.

The development runner now accepts a corpus-pinned case file, records its SHA256 and rejects mismatched corpus labels, duplicate IDs and empty questions/expected strings. Generation remains opt-in and bounded by the existing budget check/observed run ceiling. Reproduce the two final affected questions on the committed artifact:

```bash
uv run --directory backend --env-file ../.env python check_boundaries.py \
  --cases-file ../docs/evidence/issue-4-nas/pre-pr-cases-targeted.json \
  --output /tmp/issue-4-pre-pr-targeted.json
```

The two ten-question case files deliberately refer to their historical artifacts and will fail against a different hash. Rebuild the corresponding pinned snapshot before replaying them; do not relabel old captures or pretend reruns are untouched questions.

## Acceptance and PR readiness

The [earlier per-criterion matrix](batch-003.md) remains the source-quality and evidence-boundary record; its artifact/captures are historical. This check adds new direct-evidence coverage across all six topics, a fresh refusal, labelled extrapolation, a dated forecast and the corrected dinner genre. The observed support weaknesses are recorded and addressed rather than silently counted as passes. No new source category is claimed.

Full backend suite: **50 passed**. Strict mypy: **13 files passed**. Corpus/source hash validation, exact restaging/rebuild and fixed-query comparison passed. No frontend application code changed; the earlier desktop/mobile checks are recorded in batch003 rather than claimed as fresh runs here. Existing Starlette/TestClient deprecation remains.

[Provider observation](pre-pr-budget.json): usage **$2.09967133**, remaining **$7.90032867** after these calls. The observed increase from the prior snapshot is about **$0.2195**, not a final invoice; accounting can lag and earlier zero deltas do not mean generation was free. The **$4 reviewer reserve** remains. No production deployment, full 30-case evaluation or held-out score was produced.

On these bounded checks, issue #4 can proceed to a review-ready PR after its implementation review. Full retrieval/answer evaluation stays in **#8**; deployment and final resource/budget verification stay in **#9**. Those tasks and the documented memoir/article gap are not replaced by this development check.

## Final implementation review follow-up

Independent Standards/Spec review against main `62ff26a` completed in the resumed session. Spec found no actionable acceptance blocker after inspecting the latest ten saved answers. Standards found one reproduction mismatch: this runner required $4.25 remaining while the README recommended a separate $2.50 development key. The default project-key mode still retains the $4 reviewer reserve; explicit `--budget-scope development` now accepts only a separately capped key of at most $2.50, with reviewer funds reserved elsewhere in the project ledger. Both modes require a $0.25 allowance and recheck the observed balance before each question. The report records scope and applicable reserve. These observations are subject to provider accounting lag, not a hard billing guarantee. README now distinguishes the historical key setups and documents the two modes.

An offline API/provider regression reproduced the rejected fresh $2.50 key before the guard fix and passes with explicit development scope. Additional cases cover the default reviewer reserve, insufficient allowance, invalid balances, oversized/uncapped development keys, and stopping before a second question when the observed remaining allowance is too low. No paid generation was needed. The optional catalogue duplication finding was addressed by sharing the eligibility predicate between normalization and post-merge classification; existing catalogue regressions cover merged attachments and sparse records. Corpus size, archival text, embeddings, missing source categories and historical answer captures are unchanged.

Verification after these follow-up fixes: **59 backend tests passed**, strict mypy **13 files passed**, catalogue exporter **6 cases passed**, HTML exporter **2 cases passed**. The exporter suites use offline synthetic responses. The matching Playwright Chromium v1255 was installed in `/tmp/lky-playwright`; both browser suites ran with `PLAYWRIGHT_BROWSERS_PATH=/tmp/lky-playwright` outside the process sandbox because sandboxed Chromium startup was denied. No frontend application code or provider/deployment configuration changed. The existing Starlette/TestClient deprecation remains.

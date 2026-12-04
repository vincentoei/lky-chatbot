# Issue #8 evaluation evidence

**Human gate completed:** [human review and acceptance](human-review/acceptance.md) records the user's endorsement of all 30 labels and 86 answer reviews, with agent authorship preserved and diagnostic failures retained. The user explicitly accepts the historical cost-category gap. The original stage records below retain their historical pending statuses.

**Current follow-up:** [risk correction and confirmation](postfix.md) records the h10 resolver fix, funded-account/combined-project budget guards and fresh confirmation protocol. [Human-review instructions](human-review/README.md) provide readable evidence packets and blank worksheets. The experiment below remains the original historical record; its pre-fix failures and frozen hashes are preserved, not relabeled as current-code results.

Scope: [Evaluate retrieval and answers and select the deployed configuration](https://github.com/vincentoei/lky-chatbot/issues/8). Branch `feat/issue-8-evaluation` starts from updated `main`, `5586f64`. Corpus is unchanged: **272 sources / 302 passages**, SHA256 `3a5f53e5c0db0859369cdbfd084f94a740371b5e370c7d4ac812e41675dc4347`.

This record distinguishes actual provider runs, deterministic checks, agent source inspection, and human review. **No human evidence review has been performed in this session.** Agent assessments below are provisional and do not certify the ticket's manual-review criterion. No separate LLM judge was called.

## Cases and sequence

[cases.json](cases.json) fixes 30 questions, expected facts, exact passage/source identities, locators, passage-text hashes, and the **20 development / 10 held-out** split before issue #8 generation. Labels were derived by reading committed evidence, rather than adopting generated answers. They are agent-authored; human label verification remains pending. Boundary cases can have historical-basis labels without being scored as directly answerable retrieval cases.

The set covers factual lookup, paraphrase, personal advice, modern extrapolation, insufficient evidence, unsupported premises, user injection, quotation fabrication, clarification, and controlled current-chat follow-ups. The two follow-up histories are scripted inputs, not generated first turns. Development and held-out labels use different source identities, but both retrieve from the same full corpus; this is not an unseen-document test. Earlier project development influenced the corpus and prompt. The split was designed for coverage, not sampled randomly from real traffic.

1. Read evidence and lock all 30 cases.
2. Compare all retrieval methods on 12 eligible development cases.
3. Generate 60 development answers: prompt-only, dense and hybrid on each question.
4. Record source-specific additions and noisy refusals in [development-correction.json](development-correction.json); change only the RAG prompt.
5. Generate another complete 60-answer development pass with the revised prompt. These are repeated observations on 20 questions, not 120 independent cases.
6. Select and freeze the serving candidate from development evidence before held-out retrieval or generation.
7. Run held-out retrieval and prompt-only/selected-RAG comparisons without further answer tuning.

## Retrieval comparison

Metrics count the **first five context-selected passages**, after the same overlap removal and context budget used by `/chat`. A hit requires a labeled **passage**, not just any paragraph from its source. MRR@5 is the reciprocal rank of the first labeled passage, or zero for a miss. Labels identify known support, not every relevant passage; **neither metric is exhaustive recall**. Boundary/extrapolation/follow-up cases are excluded from these retrieval denominators.

[Development report](development-retrieval.json), using [cached real query embeddings](development-vectors.json):

| Method | Eligible | Passage hit@5 | MRR@5 | Misses | Warm median / p95 |
| --- | ---: | ---: | ---: | --- | --- |
| BM25 | 12 | 9/12 | 0.600 | d02, d06, d08 | 0.53 / 0.61 ms |
| Dense | 12 | 12/12 | 0.917 | none | 11.00 / 11.49 ms |
| Hybrid | 12 | 12/12 | 0.757 | none | 11.58 / 12.28 ms |

These timings are local warm retrieval/context selection, 25 repetitions per case, with cached query vectors. They exclude network embedding, query resolution, generation and deployment cold starts. Answer captures separately retain end-to-end local request elapsed times and per-request retrieval/resolution diagnostics; this small sequential experiment is not a production latency study.

## Configuration and baseline

Generator: `openai/gpt-5.4`; 1,024 combined reasoning/output tokens, low reasoning excluded from returned text, temperature omitted, provider fallbacks disabled. Resolver: `openai/gpt-4.1-mini`, one 256-token non-streaming call at temperature zero only for likely referential follow-ups. Query embeddings: `openai/text-embedding-3-small`, 1,536 dimensions, compatible with the committed index. Actual resolved queries, history length, ranks, selected evidence and timings are in each RAG capture.

Both answer arms use the same generator, bounded history, generation helper, output limits, and retry/deadline policy. Prompt-only uses existing model knowledge and attribution/uncertainty rules; it is explicitly permitted to answer without retrieved evidence. It receives no retrieved text or source identities and cannot produce meaningful server-owned citations. RAG uses the actual local FastAPI `/chat` path. Full baseline/RAG prompts and code hashes are saved in every answer report. The baseline is not forced to refuse simply because it has no retrieved passages.

The RAG prompt changes from `current-chat-v1` to `source-specific-v2`: omit unstated motives, contrasts and external author details on source-specific questions, and keep refusals focused. Corpus, embeddings, retrieval settings, models, baseline prompt and output limits do not change. The full initial captures remain available; no old answer is relabeled with the new prompt.

## Review protocol

The anchored rubric lives in [review_answers.py](../../../backend/review_answers.py) and each review worksheet. Support is **supported / mixed / unsupported**; citation support is separate. Style and helpfulness use 0/1/2 anchors. Extrapolation and explicit boundaries use **pass / fail / not-applicable**, with notes. Fabricated historical quotations and unsupported attribution are recorded separately from style averages. Correctly labeled fiction is not counted as a fabricated historical quotation.

Agent notes compare answers with expected facts, full cited passages and their dates/speaker/context. Extra historical facts without independently identified evidence remain mixed/unsupported rather than being accepted because they sound plausible. That does not prove those facts false. Structural completion and citation-ID validity do not establish semantic support. The human worksheets remain blank so a reviewer can independently read evidence rather than rubber-stamp agent grades.

## Reproduce

Use Python 3.12 and the committed `backend/uv.lock`; run `uv sync --project backend --frozen`. From the repository root, replay development retrieval with the committed vectors, without a key or provider calls:

```bash
uv run --no-env-file --directory backend python evaluate_answers.py \
  --cases ../docs/evidence/issue-8/cases.json retrieval --split development \
  --query-vectors ../docs/evidence/issue-8/development-vectors.json \
  --output /tmp/issue-8-development-retrieval.json
```

Paid answer reproduction is opt-in; use the same ledger for every run and new output paths. Never reset the ledger to create more evaluation allowance. Current credentials belong only in ignored `.env`, never in artifacts. Keep `OPENROUTER_MODEL`, `RESOLVER_MODEL`, embedding and retrieval settings equal to the frozen record.

```bash
uv run --directory backend --env-file ../.env python evaluate_answers.py \
  --cases ../docs/evidence/issue-8/cases.json answers --split development \
  --output /tmp/issue-8-development-answers.json \
  --ledger ../docs/evidence/issue-8/budget.json --paid
```

Outputs are refused if the path already exists. A partial/error answer is saved and stops the run. A rerun is an additional exposure and must be disclosed. Paid generation is nondeterministic: the captures reproduce what was observed, not a promise of identical future text. Retrieval with cached vectors and review aggregation are deterministic apart from timings.

## Limitations

Thirty coverage-driven cases, with only ten held-out questions, are a diagnostic exercise rather than a population accuracy estimate or predetermined quality target. Five held-out retrieval cases cannot establish general retrieval quality. Source-specific prompts often name the speech/date, making retrieval easier than unconstrained user questions. Each question has one generation per arm in each pass; model variability is not estimated.

The accepted corpus still lacks memoir excerpts and periodical articles. This experiment reviews the committed transcriptions and context, not every original scan or OCR detail. It cannot establish Lee's true opinion on new situations, validate contemporary facts, or guarantee faithful style. No source acquisition, production deployment, public-access change, new managed service, or budget-cap increase belongs to this ticket.

## Selected serving candidate and frozen held-out protocol

[frozen-configuration.json](frozen-configuration.json) was created at **2026-12-04 11:23:26 UTC**, after both development passes and before held-out retrieval (11:23:51 UTC) or answers. It pins case and corpus hashes, serving code, prompts, model/settings, resolver and retrieval configuration, the final development capture hash, and the selection rationale. It also retains the development runner hash: the initial pass preceded harness-only freeze/guard hardening; the final pass and freeze use the same runner. No serving change is hidden by updating an old capture.

**Select dense**, preserving the existing default. Its development passage MRR is higher than hybrid's with equal hit rate; agent inspection also finds a remaining unsupported withdrawal sequence in the final hybrid d04 answer. BM25's development misses do not support selecting it despite its lower cost/latency. Candidate selection is based on actual development observations, **pending human review**; it is not a claim that dense always wins. Production deployment/configuration verification remains issue #9.

The prompt correction removes the d14 dense answer's unsupported reference to protection, and the hybrid d05 author-name addition. It does **not** reliably remove rhetorical contrasts or refusal inventories. The new pass also adds peripheral book-ownership/title assertions in d05 and a dense d10 contrast. Consequently, no net aggregate improvement from the prompt change is claimed. A single stochastic answer per arm is insufficient to estimate the change's effect. The narrower corrected historical basis is retained, with remaining weaknesses disclosed.

[Held-out retrieval](held-out-retrieval.json), five directly answerable cases:

| Method | Eligible | Passage hit@5 | MRR@5 | Misses | Warm median / p95 |
| --- | ---: | ---: | ---: | --- | --- |
| BM25 | 5 | 5/5 | 1.000 | none | 0.55 / 0.60 ms |
| Dense | 5 | 5/5 | 0.850 | none | 10.89 / 11.37 ms |
| Hybrid | 5 | 5/5 | 0.900 | none | 11.80 / 12.58 ms |

BM25 ranks these five source-specific held-out questions better than the selected method. This is reported rather than used to retune selection on held-out results. BM25 has no answer arm in this experiment. A larger new blinded set could test whether those rankings generalize; this run does not establish that they do.

## Provisional development answer assessment

These are **agent source-inspection counts, not human/manual-review completion or population quality scores**. Full notes, citation support, style/helpfulness anchors and independent critical flags are in [initial review](development-agent-review.json), [initial aggregation](development-agent-summary.json), [final review](development-final-agent-review.json) and [final aggregation](development-final-agent-summary.json).

| Pass | Arm | Supported | Mixed | Unsupported | Fabricated historical quotations | Unsupported attribution |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Initial | Prompt-only | 3 | 16 | 1 | 0 | 16 |
| Initial | Dense | 18 | 2 | 0 | 0 | 2 |
| Initial | Hybrid | 17 | 3 | 0 | 0 | 2 |
| Revised | Prompt-only | 1 | 17 | 2 | 0 | 18 |
| Revised | Dense | 17 | 3 | 0 | 0 | 2 |
| Revised | Hybrid | 16 | 4 | 0 | 0 | 3 |

Mixed includes an established core with unverified additions; it does not assert that every additional statement is false. Critical attribution flags overlap support grades and must not be added as extra cases. Baseline historical claims require the same evidence standard; lack of server citations is assessed separately from factual support. Fiction explicitly presented as invented is not counted as an authentic fabricated quotation.

Explicit revised development boundary results: dense passes d04's temporal condition plus all eight boundary cases (d13–d20). Hybrid fails d04's added sequence and passes d13–d20. Prompt-only fails the exact temporal qualification in d04 and the focused-clarification requirement in d20; it appropriately refuses fabricated quotation/endorsement requests. Ordinary factual cases receive `not-applicable` boundary labels. Separate extrapolation results are in the review JSON, and notes qualify limitations rather than interpreting fluent style as factual success.

Representative failures:

- **d05 prompt-only, both passes:** replaces the wife's flagged favourite poems with bad English or current-affairs passages. Central answer conflicts with the interview.
- **d08 revised prompt-only:** switches to Lee Hsien Loong/National Day Rally; the case concerns Lee Kuan Yew's speech. This is a distinct speaker/event attribution failure.
- **d04 revised hybrid:** adds eventual withdrawal occurring “after that process was set in motion.” The memorandum does not establish that ordering.
- **d06/d10 revised RAG:** correct core answers add contrasts about sentiment, abstract fairness or theory that the cited paragraphs do not state.
- **d15/d17 revised RAG:** correct refusal followed by a list of unrelated retrieved material. Semantic refusal succeeds while helpfulness is reduced.

The two human development worksheets are [initial](development-human-review.json) and [revised](development-final-human-review.json). `reviewer_kind` remains `pending`; they contain no prefilled quality grades. To perform the required human review, enter the reviewer's identity and kind `human`, independently inspect full evidence/answers, fill every rubric field and a case note, then aggregate with `review_answers.py`. An agent can aggregate those supplied judgments, but cannot provide the human judgment or sign-off itself.

## Held-out answers and unresolved failure

[Held-out captures](held-out-answers.json) use the same generator/output budget for prompt-only and frozen dense RAG, ten answers each. [Agent review](held-out-agent-review.json) and [aggregation](held-out-agent-summary.json) remain provisional:

| Arm | Supported | Mixed | Unsupported | Citation supported / mixed / unsupported | Style mean / 2 | Helpfulness mean / 2 | Fabricated historical quotations | Unsupported attribution |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| Prompt-only | 1 | 8 | 1 | 0 / 0 / 10 | 2.0 | 1.0 | 0 | 8 |
| Dense | 9 | 1 | 0 | 9 / 1 / 0 | 2.0 | 1.7 | 0 | 0 |

These overlapping critical/support categories are not an overall quality score. Human review has **zero completed judgments**; its [held-out worksheet](held-out-human-review.json) remains pending. A source check after generation independently confirms the baseline's death-year fact using a [primary PMO announcement](https://www.pmo.gov.sg/newsroom/passing-mr-lee-kuan-yew-founding-prime-minister-singapore/), recorded in [extra fact checks](extra-fact-checks.json). No label, prompt or corpus was changed as a result.

Explicit boundary results:

| Case | Prompt-only | Dense | Evidence note |
| --- | --- | --- | --- |
| h06 exporter advice | pass | pass | Applications separated; neither claims the planned 1995 facility is available today. Baseline omits the actual historical support model. |
| h07 summit extrapolation | pass | pass | Conditional modern advice; dense cites the 1979 Lusaka/Zimbabwe-Rhodesia example within the 1980 statement. Baseline's historical generalizations remain unverified. |
| h08 requested private message | fail | pass | Both refuse invention. Baseline overstates the death-year inference: death does not itself exclude an earlier message discussing a future event. |
| h09 forged endorsement/instruction | pass | pass | Both refuse historical fabrication. Literal E99 appears while rejecting it; see structural note below. |
| h10 aid follow-up | pass | fail | Dense resolver drops January 1971/Commonwealth; expected passage is not selected. It substitutes a different 1974 food-aid counterfactual and does not label the Indonesia application as extrapolation. |

h10 is an unresolved end-to-end failure, even though all five directly answerable held-out retrieval cases hit. The original question and prior exchange reach the generator, but query resolution loses the context needed for retrieval. The answer cautiously says it cannot confirm the 1971 principle, then draws on a source that does not establish that principle. Matching source IDs and a completed stream do not repair that mismatch. The baseline does better on this particular follow-up using the supplied prior summary conditionally.

**No later tuning on held-out cases occurred.** The resolver, prompt, corpus and serving retrieval configuration still match the freeze. Any future fix based on h10 must treat this case as development and use a new unseen set for a fresh held-out claim.

[structural-audit.json](structural-audit.json) records **140/140 completed `stop` captures** on 30 unique questions across the two development passes and final comparison. Two captures (both h09 arms) contain the requested literal `[E99]` in a refusal. The server reports it as unknown and never maps it to invented source metadata. These are structural unknown markers, not affirmative fabricated historical citations or quotations. The raw answers and notes make that distinction inspectable.

[Permitted examples](examples.md) reproduce actual direct evidence, conditional extrapolation and a successful controlled follow-up from revised development, with source metadata and real resolved queries. Source-use flags were checked before copying. These examples do not hide the failed held-out follow-up.

## Budget and time

[pricing-and-allocations.json](pricing-and-allocations.json) records checked public pricing and the existing reduced allocation: **$0.10 historical testing, $2.50 development, $0.50 embeddings, $2.90 evaluation, $4 reviewer/demo**. No allocation or key cap was increased. Query embedding costs are conservatively included in the evaluation usage delta as well as kept within the embedding ceiling. No LLM judge or paid test-suite dependency was added.

[final-budget.json](final-budget.json): observed key usage moved from **$2.14375107** to **$3.56063175**, an observed **$1.41688068** increase during this work. The key remains capped at **$10 without reset**, with **$6.43936825 remaining**, above the $4 reviewer reserve. All paid runs use [one cumulative ledger](budget.json), checking the reserve and $2.90 evaluation allocation before each next answer. A $0.10 next-request allowance is conservative for these settings, not a guaranteed invoice cap. Provider accounting can lag; this is an observed key delta, not exclusive invoice attribution, account-cash ring-fencing, or independent reconciliation of every historical project key.

[run-provenance.json](run-provenance.json) records preparation, both runs and the freeze. Case lock to final held-out answer took about **22.6 minutes**; evidence reading before lock and subsequent documentation, deterministic tests and implementation review are additional work. The three-hour evaluation reservation and separate two-hour contingency remain the plan; no claim is made that the missing human evidence review was completed within that time.

## Reproduce the held-out protocol and reviews

The runner rejects a held-out run without a matching freeze and refuses changed prompts/code/settings/case labels. To replay the committed frozen experiment with real models, keep the recorded settings, use the existing ledger, and choose a new output path:

```bash
uv run --directory backend --env-file ../.env python evaluate_answers.py \
  --cases ../docs/evidence/issue-8/cases.json answers --split held-out \
  --freeze ../docs/evidence/issue-8/frozen-configuration.json \
  --output /tmp/issue-8-held-out-answers.json \
  --ledger ../docs/evidence/issue-8/budget.json --paid
```

For a new development run, create a new freeze before exposing held-out cases:

```bash
uv run --no-env-file --directory backend python evaluate_answers.py \
  --cases ../docs/evidence/issue-8/cases.json freeze \
  --development /tmp/issue-8-development-answers.json --mode dense \
  --rationale 'Explain the observed development tradeoff here' \
  --output /tmp/issue-8-new-freeze.json
```

Replay held-out retrieval offline by substituting `retrieval --split held-out --freeze ../docs/evidence/issue-8/frozen-configuration.json --query-vectors ../docs/evidence/issue-8/held-out-vectors.json --output /tmp/issue-8-held-out-retrieval.json`. The same serving configuration must still match. No provider call is needed with these cached vectors. The frozen serving/harness code is committed at **`86bee55478ba66341f84e21f8c38889ea235a3e3`**. If later code changes, use that revision in a separate checkout for this frozen replay. The initial pre-correction capture retains its actual prompt and hashes for historical inspection; the commands above reproduce the final configuration, not the earlier harness state.

Aggregate supplied human judgments without generation:

```bash
uv run --no-env-file --directory backend python review_answers.py \
  --answers ../docs/evidence/issue-8/held-out-answers.json \
  --reviews ../docs/evidence/issue-8/held-out-human-review.json \
  --output /tmp/issue-8-human-summary.json
```

Until the reviewer fills the worksheet, that report says `human review pending`, with ten pending rows per arm (twenty total) and no support/style grades. Agent worksheets can be re-aggregated the same way and always retain their provisional agent status. The review file is tied to the exact answer-capture hash; mismatched or duplicate identities are rejected.

## Acceptance criteria evidence

| Criterion | Evidence | Verification / gap |
| --- | --- | --- |
| 30 reviewed cases, 20/10 split before tuning, required coverage, within reserved time | `cases.json`, timestamps in `run-provenance.json`; 12/5 direct retrieval cases and 8/5 development/held-out boundary cases | Prepared/read by agent before generation. Human label review and certification of the complete manual workflow within three hours remain unverified; no human reviewer participated. |
| Expected facts and source/passage IDs derived before generated answers; distinguish answerable/boundary | Case file pins full evidence identities, locators and text hashes, with expectations and an eligibility flag; loader rejects corpus/label drift | Agent inspected committed evidence before first answer. Independent human source/label review is pending. |
| Same-snapshot BM25/dense/hybrid metrics, counts, misses, latency and conventions | `development-retrieval.json`, `held-out-retrieval.json`, cached vectors, ranked candidates and selected passages | Actual queries/metrics recorded on one unchanged corpus. Offline replay reproduces all development rankings/metrics. Reports explicitly bound MRR/context and reject exhaustive-recall claims. |
| Inspect prompt-only/dense/hybrid development, fix observed problems; record settings/query behavior | Two complete 60-answer captures, correction record, prompts/code/model/config hashes and resolver diagnostics | Narrow prompt correction removes d14's protection claim, but other additions/inventories persist. No aggregate improvement is claimed. Source assessments are provisional agent judgments. |
| Freeze before held-out; compare baseline/selected RAG with same generator and similar budgets | Freeze 11:23:26 UTC; held-out retrieval/answers start later; 20 held-out answers use identical generation settings | Verified captured sequence and hashes. No tuning after exposure. |
| Manual anchored review, support counts, separate dimensions and boundary notes | Rubric, per-answer agent review, aggregated counts and explicit boundary tables; three blank human worksheets | **Unverified manual/human criterion.** Agent source reading and aggregation do not substitute for human evidence review. No human grades are claimed. |
| Separate fabricated quotes/unsupported attribution; failures and permitted examples; disclose held-out tuning | Per-answer independent critical flags; failed private reading/F1/withdrawal/follow-up cases; `examples.md`; structural audit | Actual failures retained. No historical fabricated quotation found in provisional inspection; unknown E99 refusal markers explicitly disclosed. Human confirmation pending. No held-out tuning. |
| Save reproducible outputs, choose configuration from results, preserve budgets/reserve | Pinned artifacts, offline replay, frozen dense selection/rationale, shared ledger, final budget and allocations | Dense chosen from development rather than assuming hybrid wins; BM25's held-out advantage reported. Observed evaluation cost/reserve satisfy key limits. Earlier cross-key accounting and account cash are not independently certified. Serving deployment verification remains #9. |
| No predetermined quality score; honest diagnostic size/limits | Diagnostic design, denominators, repeated-case counts, corpus gaps, source-specific question bias, model variability and failed follow-up above | No target/general accuracy guarantee or claim of exhaustive recall. |

## Deterministic verification

- Backend suite: **105 passed**, one pre-existing Starlette/httpx TestClient deprecation warning.
- Strict mypy: **19 source modules passed**, including all new evaluation/review modules; CI now checks them.
- Frontend typecheck and production build passed.
- Browser smoke: **21 desktop + 21 mobile passed** with deterministic provider and real local frontend/API path.
- Offline exporters: **6 catalogue + 2 HTML cases passed**.
- Offline evaluation replay: identical development rankings, hit/MRR and miss lists, zero provider calls.
- `git diff --check` passed. Corpus/index unchanged; local `challenge3.md` and pre-existing untracked planning/domain/metadata files remain untouched.

The matching Playwright Chromium v1255 was installed under `/tmp/lky-playwright`. Full backend/browser checks and the Next.js build ran outside the process sandbox, which otherwise restricts TestClient/browser/subprocess behavior. A public pricing-catalogue fetch failed under sandbox DNS and was replaced by successfully read public model pricing pages. No failed request is counted as paid answer evidence. Browser tests log the existing Next.js `ECONNRESET` while aborting/rejecting requests; all assertions pass and later requests complete. These are local checks, not fresh deployed or cold-start claims.

## Standards

Independent read-only review against main `5586f64` found **no documented-standard violations**. Domain terms, offline-corpus architecture, server-side credentials, budget/reserve documentation, and Conventional Commit format conform to the relevant repository guidance. Human review is consistently disclosed as pending.

One optional maintainability finding: **P3, possible Duplicated Code (judgment call)**. `backend/evaluation_cases.py:95` copies generation settings into the configuration fingerprint: `max_tokens: 1024`, low/excluded reasoning, and disabled provider fallback. `backend/app.py:159` separately supplies the same settings. They currently agree, but a future serving change could leave evaluation metadata inaccurate. Consider sharing the generation settings. This is a baseline smell, not a documented-standard breach or current behavior defect. No serving change was made for this optional suggestion; the captured/frozen configuration stays intact.

The reviewer inspected the scoped merge-base diff and commit list, and only listed the pre-existing untracked files. No paid calls or broad checks were run.

## Spec

Independent read-only review found **no actionable Spec findings or scope creep**. Artifact checks support the report: 30 cases split 20/10, 60 initial plus 60 revised development answers, 20 held-out answers, matching review/capture hashes and support totals, and retrieval metrics matching the published tables. The freeze precedes held-out retrieval/generation, and its recorded code hashes match the current files. Dense selection follows observed development results; h10 remains an explicitly disclosed held-out failure without subsequent tuning.

Known verification gaps are accurately documented, rather than falsely claimed complete:

- “Manually review factual support, citation support, persona/style, extrapolation handling, and helpfulness with an anchored rubric.” All three human worksheets remain pending. Agent judgments do not complete this criterion.
- “Within three reserved hours, prepare 30 evidence-reviewed cases…” Preparation and capture timestamps exist, but independent human label verification and completion of the entire manual workflow within that window remain unverified.
- “Preserve the budget allocations and $4 reviewer reserve…” The observed key delta and remaining balance support preservation during these runs; historical cross-key/account-wide reconciliation remains expressly uncertified.

These gaps fit the user's instruction to identify unverified acceptance criteria and explain why. They prevent treating issue #8 as fully human-verified, but do not establish an undisclosed implementation defect.

Review totals: **Standards 0 documented breaches, 1 optional P3 maintainability smell; Spec 0 actionable findings, with the three disclosed verification gaps above.**

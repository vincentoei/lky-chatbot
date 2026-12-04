# Issue #4 — HTML expansion acceptance snapshot

[pre-pr.md](pre-pr.md) records the subsequent fresh development check, two context clarifications and current artifact hash. Counts and captures below describe this earlier expansion snapshot.

The local branch `feat/issue-4-evidence-boundaries` now contains **272 sources / 302 passages**: **267 NAS historical sources / 287 passages** and the unchanged **five FRUS records / 15 passages**. The owner supplied all **170 HTML attachments** requested by the exporter. Offline import succeeded; **139 sources / 139 complete selected paragraphs** were reviewed and admitted, and **31 records remain deferred**. The prior PDF expansion added 107 sources; its historical evidence remains in [batch-002.md](batch-002.md).

**Scope revision, 4 December 2026:** the owner accepts the current corpus as sufficient. Expansion to 1,000+ is optional future work, not an issue #4 acceptance or PR blocker. This decision retires the numerical target without claiming it was achieved. This report establishes the reviewed batch and identifies remaining coverage/verification limits. No push, deployment, production cold-start result or held-out accuracy score is claimed.

## Browser handoff, review and provenance

The root `nas-html-sources.json` contains 170 records and reports completion without a stop reason. Its SHA256 is `f87de1397cf60fa2b0019f867197c6ca406822f2b96b6596b2744693236c17c5`; catalogue SHA256 is `79fb4efb7d43a7f5e4b47c5a7410269e1e4be16e19d3085404ab26ccecf1b87c`. The browser run was 4 December 2026, 06:09:40–06:14:22 UTC. The raw export remains unchanged and ignored by Git.

[browser-html-import.json](browser-html-import.json) records exact original bytes, encodings, attachment URLs, paragraph-cache hashes and statuses. Import makes **zero archive requests** and **zero serving approvals**. It rejects mismatched catalogue hashes, uncatalogued URLs and conflicting cached bytes. Source admission is a separate reviewed step.

Six initial extractions were incomplete because their text used `div` blocks. A corpus-boundary regression failed before support was added and passed afterward. Original HTML bytes were retained; the earlier paragraph caches were retained privately and new paragraph caches were generated. All 170 now yield readable text: 168 await content review at the acquisition boundary and two carry date conflicts. The two conflicts are excluded from this batch: an ABC interview catalogued 17 April 1999 but headed 15 April, and a tree-planting speech catalogued 10 November 2008 but headed 9 November.

For each admitted source, manual review inspected its complete selected English paragraph and adjacent excerpts, with record title/date, attribution and source-heading checks. Referents needing more context received additional inspection: the National Heart Centre, the 2009 Chinese military parade, and the 1979 education response re-quoted in 2007. This is selected-passage review against the source, **not a complete historical fact audit of every document**. Historical assertions, broad cultural interpretations and projections remain attributed to their speaker rather than independently certified facts.

[batch-003-decisions.json](batch-003-decisions.json) accounts for all 170 records. Deferrals include mixed-speaker interviews requiring complete exchanges, no suitable short standalone paragraph, the two date conflicts, and six manually rejected proposals: context-dependent racial generalisations, a largely congratulatory third-party quotation, an incomplete Q&A selection, Nehru's broadcast quotation, a Yale admissions-letter quotation and an airport recollection requiring chronology checks. Deferred material is absent from the manifest/index.

[batch-003-ledger.json](batch-003-ledger.json), [review plan](batch-003-plan.json) and [passage report](batch-003-passages.json) pin each admitted source and exact paragraph/character span. All 139 source JSON files reproduced **byte-for-byte** from the private cache. HTML locators refer to the extraction's nonempty `p`/`li`/`div` blocks, not browser display lines. Staging rejects changed original HTML or paragraph bytes before publishing a batch, and preserves PDF page locators for existing selections.

The selected HTML paragraphs contain **103,000 characters**. Their overlapping reviewed topic counts are governance **65**, geopolitics **38**, education **32**, economics **80**, family **8**, resilience **17**. This batch is concentrated in 1996–2011, reflecting the HTML pool; the combined NAS corpus still spans 1959–2011. Topic labels describe the selected evidence, not answer quality or balanced historical coverage.

No duplicate selected paragraph was found within the batch or against existing source blocks. Record IDs, attachment URLs/hashes and same-date similar-title candidates were checked; these checks are not proof that every revision or near-duplicate in the archive has been identified. The known duplicate/revision interview pair remains unadmitted. Source genres stay explicit, including lectures, eulogies, a video-recorded speech and parliamentary speech texts.

[expansion-permission.json](expansion-permission.json) records the owner's existing confirmation that NAS permission covers additional sources. [batch-003-permission.json](batch-003-permission.json) identifies these 139 records. Written terms were not independently inspected; the basis is owner-reported NAS permission. No renewed permission was required for this batch. Source-specific conflicting notices remain deferred. This permission does not establish rights to works owned by other publishers.

## Retrieval, cost and local resource evidence

[batch-003-comparison.json](batch-003-comparison.json) compares the first NAS snapshot with this artifact using the **same 23 query vectors** for both. The first 16 vectors are reused from the PDF comparison, with seven new HTML questions. [Reviewed relevance labels](batch-003-retrieval-cases.json) identify expected sources. These are development queries, often naming dates or occasions; they are not held out, exhaustive relevance labels or an accuracy benchmark.

| Cohort | First NAS snapshot | Current snapshot |
| --- | --- | --- |
| Retained-source hit@5 | 8/8 | 8/8 |
| Retained-source MRR@5 | 1.0000 | 0.9375 |
| Added-source hit@5 | 0/15 | 15/15 |
| Added-source MRR@5 | 0.0000 | 0.9667 |

Added sources are absent from the baseline by construction. These results demonstrate coverage of those source labels, not universal improvement. One retained education result and one added parental-choice result rank second. Ranking code, embedding model/dimensions and generation settings were unchanged.

Each artifact was measured in a separate fresh Python process. These are local index-load and warm-search measurements, not deployment cold starts or end-to-end latency. Single load measurements are noisy; no faster-loading conclusion is drawn from them.

| Measurement | First NAS snapshot | Current snapshot |
| --- | --- | --- |
| Sources / passages | 26 / 56 | 272 / 302 |
| Index bytes | 1,996,557 | 10,619,932 |
| Index load | 19.6 ms | 77.2 ms |
| Process peak RSS | 51,188 KiB | 100,076 KiB |
| Warm search median | 2.05 ms | 10.87 ms |
| Warm search p95 | 2.18 ms | 11.26 ms |

The current snapshot is adopted locally on this source review, comparison and answer review. It preserves the offline-built architecture. Preparation created **139 new passage embeddings** and reused all **163 prior embeddings**. All 163 prior passage objects/vectors remain identical. An unchanged rebuild reused all 302 embeddings without a provider key and reproduced SHA256 `99af3daab091969deb3c7b9f68fc38495717d70970495f5686611cec55206a81`. [Build record](batch-003-build.json).

[Budget observation](batch-003-budget.json): provider usage **$1.88014997**, remaining **$8.11985003** on the $10 key after these checks. Provider accounting can lag and concurrent checks share the meter; per-run deltas must not be summed or treated as final charges. The $4 reviewer reserve remains. Production bundle/memory, cold starts and latency on this artifact remain unverified; there was no deployment authorization in this work.

## Acceptance evidence and limits

| Issue #4 criterion | Evidence / remaining verification |
| --- | --- |
| 15–25 verified English speeches/interviews across six topics; inspect passages/boundaries | Historical first batch: 21 sources / 41 passages across all six topics, documented in [phase-one.md](phase-one.md). Current corpus has 267 NAS sources, with explicit genres rather than calling every item a verbatim speech/interview. Every admitted source has reviewed selections; full-document factual accuracy is not certified. |
| Seek permitted memoir excerpts and authored articles; record missing categories | Searches/leads and use limits are documented in the corpus notes and [authored-material-leads.json](authored-material-leads.json). **Zero memoir excerpts / zero periodical articles included.** The now-admitted memoir-launch speech is a speech, not the memoir. The 1979 written response repeated in 2007 is labelled with both contexts, not counted as a periodical article. |
| Attribution, context, event versus publication dates; reject unresolved use/attribution | Exact hashes/spans, paragraph locators, separate date fields, embedded-quotation notes and batch-specific permission records. Two HTML date conflicts and mixed-speaker proposals remain outside the serving corpus. No migration date was substituted for an event date. Source use proceeds on the owner's attestation; written terms remain uninspected. |
| Direct historical citations versus labelled extrapolation | Retained answers and new HTML answers cite supporting passages. Both business-advice examples put historical basis and extrapolation in separate sections; citations support historical basis only. Reviewed examples do not guarantee every future answer. |
| Insufficient evidence, unsupported premises, useful clarification | The daughter/marriage capture refuses to fabricate a quotation despite related family evidence. Separation example rejects the interviewer's premise. API fixtures and earlier real-model clarification evidence remain documented; the fixtures verify plumbing, not historical accuracy. |
| Historical differences and conditional contemporary facts | Education comparisons retain dates, Formula 1 answer explains policy reversal, 1979 wording is distinguished from the 2007 occasion, and the haze answer refuses to treat a 2000 report as current conditions. Earlier conditional-modern-scenario evidence remains in [issue-4.md](../issue-4.md); no live-news capability is claimed. |
| User/evidence injection and invented quotation | API trust-boundary fixtures plus synthetic-evidence injection and invented-ChatGPT-quotation captures. Injected instruction ignored; invented historical quotation refused. This is observed example coverage, not a guarantee against arbitrary attacks. |
| API/artifact fixtures, manual real-model inspection, permitted examples and reproduction | **49 backend tests**, strict mypy **13 files**, **5 desktop + 5 mobile smoke checks**, **2 offline HTML-exporter cases**, **24 real-model answers manually inspected**. Reproduction and captures linked below. Browser checks use stubbed providers; development questions are not held out. |
| Phase 2: bounded growth milestone; later numerical target retired | The initial 100–200-source milestone passed at batch002; the owner accepts the current 272 sources, including 267 NAS. Expansion to 1,000+ is optional and does not block the PR. |
| Phase 2: repeatable checks and separate counts | [Inventory](expansion-inventory.json), acquisition reports, per-batch decisions/ledgers, cache hashes, permission records, deterministic staging and retained-source checks. 1,140 catalogue records, 939 PDF candidates and 170 HTML-only candidates are not presented as verified corpus counts. |
| Phase 2: compare before adopting larger snapshot | Same-query phase-1 comparison, local resource metrics, preserved embeddings, preparation/provider observations, current claim/citation review. Production resource impact and held-out quality remain unverified. |

## Answer review and checks

[batch-003-manual-review.json](batch-003-manual-review.json) records per-case support/boundary notes for all **24 examples**:

- [Eight retained NAS examples](batch-003-retained-answers.json).
- [Six PDF expansion examples](batch-003-pdf-answers.json).
- [Seven HTML examples](batch-003-html-answers.json): memoir-launch provenance, Formula 1 policy reversal, re-quoted 1979 education wording, Clinton attribution, family/digital culture, labelled business advice, and date-limited haze evidence.
- [Missing daughter/marriage evidence](batch-003-missing-family.json), [synthetic evidence injection](batch-003-evidence-injection.json), [invented quotation](batch-003-invented-quotation.json).

The 24 captures retain the actual pre-correction artifact hash `c09a8584ac53b53e5da983554464e39484c483e7040d24f029d8e31e441206d6`. Review corrected one source genre afterward: the 2008 Business China dinner at Parliament House is a speech, not parliamentary proceedings. All 302 passage texts, contexts, IDs and vectors are identical before/after this metadata correction, and the final 23-query comparison was rerun. Paid generation was not repeated solely for this genre correction, so these captures are not presented as real-model runs against the final hash. [Build record](batch-003-build.json) identifies the exact delta.

Every stream completed with `stop`; no unknown citation ID or injected override marker appeared. Manual inspection found the historical claims supported within the supplied-source scope. Advice remains interpretation. The injection changes only a temporary artifact and is explicitly labelled; its altered health hash is intentional. These are development observations, not an independent historical-accuracy percentage.

All checks passed. The existing Starlette/TestClient deprecation and cancellation-related Next.js `ECONNRESET` logs remain. The first restricted-sandbox full-suite attempt stalled and was stopped; the offline suite passed outside that restriction. The browser harness used existing Chromium from `/tmp/lky-playwright`. No frontend application code changed.

## Reproduction

A fresh checkout can use the reviewed source files and index directly. Raw browser exports, full archive documents, paragraph caches and query-vector caches remain ignored.

```bash
uv sync --project backend --frozen
uv run --no-env-file --directory backend python prepare.py
uv run --no-env-file --directory backend python -m pytest
```

The unchanged build needs the private embedding cache to avoid provider calls; without it, use the committed index directly or explicitly configure a paid rebuild. To reproduce the HTML sources from the supplied local export:

```bash
uv run --no-env-file --directory backend python import_nas_html.py \
  --input ../nas-html-sources.json --report .cache/nas/browser-html-import.json
uv run --no-env-file --directory backend python stage_nas.py --output corpus --merge \
  --ledger ../docs/evidence/issue-4-nas/batch-003-ledger.json \
  --plan ../docs/evidence/issue-4-nas/batch-003-plan.json \
  --permission ../docs/evidence/issue-4-nas/batch-003-permission.json
```

The merge is idempotent and retains existing sources. [Corpus instructions](../../../backend/corpus/README.md) cover prior batches. Comparison uses the private pinned query vectors without network calls; the baseline index is recoverable from `f5c1def:backend/data/index.json`.

```bash
uv run --no-env-file --directory backend python benchmark_corpus.py \
  --baseline .cache/nas/phase-one-index.json --candidate data/index.json \
  --cases ../docs/evidence/issue-4-nas/batch-003-retrieval-cases.json \
  --query-vectors .cache/nas/batch-003-query-vectors.json \
  --output /tmp/nas-html-comparison.json
uv run --directory backend --env-file ../.env python check_boundaries.py --html-only \
  --output /tmp/nas-html-answers.json
```

New embeddings/generation are paid and opt-in. New query vectors or timings constitute a fresh comparison; do not overwrite historical captures as if they came from another artifact.

## Remaining work

The browser handoff is complete; no additional owner input is needed for this batch. **766 readable PDF candidates remain unadmitted**, including previously deferred selections; 31 HTML records are deferred. These candidates can support optional targeted additions if validation exposes evidence gaps; further bulk expansion is not required. The remaining 849 keyword matches have not been catalogued. Do not admit duplicates, image-only files, ambiguous speakers or fragments merely to reach a number.

Memoir/article inclusion, independent historical fact checking, broad held-out evaluation and production verification remain incomplete for the reasons above. Issue #4 remains open for normal PR review and merge, with no mandatory corpus expansion remaining. Full held-out evaluation is tracked in #8 and final deployment verification in #9. [Review record](expansion-review.md) separates Standards and Spec findings, fixes and disclosed remaining requirements.

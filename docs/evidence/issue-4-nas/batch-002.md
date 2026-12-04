# Issue #4 — first expansion milestone

Historical 133-source snapshot. [batch-003.md](batch-003.md) records the subsequent 272-source continuation and successful browser HTML handoff. Hashes, counts and captures below remain tied to this earlier snapshot.

The local corpus now has **128 NAS historical sources / 148 selected passages**, alongside the unchanged **5 FRUS records / 15 passages**: **133 sources / 163 passages**. Batch 002 adds **107 sources / 107 reviewed paragraphs** from 150 PDF candidates. This meets the first 100–200-source growth milestone. **The 1,000+ target is not complete**, and issue #4 remains open. No push or deployment is claimed.

NAS source dates run from **17 January 1959 to 23 April 2011**. Source types remain explicit: the collection includes a précis, comments on a report, a film script read aloud, a written message, excerpts and a tribute. They are not all certified verbatim speeches/interviews, and none is relabelled to fill a memoir or periodical-article category. Only reviewed selections are served, not all text from the PDFs.

## Source review and use

[expansion-permission.json](expansion-permission.json) records the owner's confirmation that NAS permission extends beyond the first 21 sources. [batch-002-permission.json](batch-002-permission.json) identifies the exact admitted batch and the same reported uses. The basis remains owner-reported NAS permission; written terms were not independently inspected. Source-specific conflicting notices are deferred rather than cleared by assumption.

[batch-002-acquisition.json](batch-002-acquisition.json) records the 150-candidate acquisition. [batch-002-decisions.json](batch-002-decisions.json) records admission or deferral for every candidate. For every admitted source, the complete selected English paragraph, source heading and neighboring excerpts were inspected; the PDF/page-cache hashes and exact character spans were checked. This is not an independent audit of all historical assertions in every PDF. The other **43 candidates remain outside this batch**, including wrong-date attachments, isolated interviewer questions, third-party quotations without attribution context, footnotes, incomplete page fragments and low-substance selections.

Examples of observed exclusions:

- Record `7628d917…`, catalogued 10 September 2001, links to a Q&A headed 6 September 2001. Neither date is silently substituted.
- Record `7856bca8…` says 1984 in the catalogue and 1994 in the PDF heading.
- An October 1984 discussion proposal selected Sherwell's question. It was rejected as evidence of Lee's answer.
- A 1993 source selected another writer's quotation about Asian business networks without its introduction. It was deferred.
- The 11/13 October 1991 edited-and-combined speeches were deferred because the selected paragraph could not be assigned to one event.

[batch-002-ledger.json](batch-002-ledger.json), [plan](batch-002-plan.json) and [passage hashes](batch-002-passages.json) make the accepted selections reproducible. The 107 paragraphs contain **72,390 characters**, approximately **63–484 tokens** each. All 107 source JSON files reproduced byte-for-byte from the pinned private cache. The prior 56 passage objects/vectors are unchanged, including all original FRUS evidence.

New selected-source topic counts overlap: governance **48**, geopolitics **37**, education **32**, economics **53**, family **6**, resilience **6**. These are review labels, not answer-quality measurements. Family additions are mainly policy/education material; a political merger metaphor is explicitly not personal marriage advice.

## Acquisition inventory and access limit

The existing catalogue has **939 eligible PDF candidates** and **170 HTML-only candidates**. The PDF run processed all **918 candidates beyond the first 21**. Its status counts are: **873 extracted and awaiting content review**, **29 with little extractable text**, **11 requiring source-specific use review**, **3 with date conflicts**, **1 duplicate attachment** and **1 exceeding the 20 MB acquisition cap**. These are acquisition classifications, not serving approvals. The cache contains **938 PDFs / 99,620,700 bytes**; full PDFs and text caches remain ignored.

[all-pdf-acquisition.json](all-pdf-acquisition.json) and [expansion-inventory.json](expansion-inventory.json) retain the detailed inventory and explain the initial manifest-count field. Of the extracted queue, 107 are admitted here; **766 are not admitted**, including selections deferred for further context. No count of downloaded records is presented as a count of verified corpus sources.

HTML acquisition encountered HTTP202 responses. The initial collector treated them as unavailable and attempted 113 different URLs. After a status/header probe identified `x-amzn-waf-action: challenge`, the process was stopped, preserving its partial report. A regression failed on that case; the collector now stops immediately on challenge/captcha headers, including HTTP202. No verification challenge was solved or retried. [all-html-acquisition.json](all-html-acquisition.json) preserves the original run; [expansion-inventory.json](expansion-inventory.json) records the diagnosis. Zero HTML sources were cached or admitted by that run.

The owner confirmed that the speech loads in their normal browser. The tested [browser exporter](../../../scripts/export_nas_html.js) and [offline importer](../../../backend/import_nas_html.py) provide a route through that working session. At this snapshot, live browser export/import had not yet occurred. The subsequent complete export/import and139 reviewed admissions are recorded in batch003. The known PDF pool alone, even before exclusions and alongside five FRUS records, cannot reach 1,000 sources; HTML content or more catalogue records is necessary. The remaining 849 keyword matches are still uncollected.

## Same-query retrieval and resource comparison

[batch-002-comparison.json](batch-002-comparison.json) compares the first NAS snapshot with the candidate using the **same 16 query vectors** and [reviewed source-relevance labels](batch-002-retrieval-cases.json). Eight queries target retained sources; eight target added sources. These are development queries, often naming the date/occasion, not held-out evaluation or exhaustive passage relevance.

| Cohort | First NAS snapshot | Expanded snapshot |
| --- | --- | --- |
| Retained-source hit@5 | 8/8 | 8/8 |
| Retained-source MRR@5 | 1.0000 | 0.9375 |
| Added-source hit@5 | 0/8 | 8/8 |
| Added-source MRR@5 | 0.0000 | 0.9375 |

The new sources are absent from the baseline by design; the added-source result demonstrates coverage of those labels, not a universal retrieval-quality improvement. The retained education case moved from rank one to rank two; the added parental-choice case also ranked second. No ranking algorithm was changed.

Each resource measurement ran in a fresh local Python process. These are index-loading and warm dense-search measurements, **not Vercel cold starts or end-to-end chat latency**.

| Measurement | First NAS snapshot | Expanded snapshot |
| --- | --- | --- |
| Sources / passages | 26 / 56 | 133 / 163 |
| Index bytes | 1,996,557 | 5,759,299 |
| Index load | 15.0 ms | 62.5 ms |
| Process peak RSS | 50,296 KiB | 71,540 KiB |
| Warm search median | 2.06 ms | 6.07 ms |
| Warm search p95 | 2.17 ms | 7.33 ms |

The measured first expansion is adopted locally on this evidence. Production memory, cold-start and latency on the enlarged artifact remain unverified. The offline-built architecture and provider budget are unchanged.

## Acceptance evidence

| Criterion | Evidence and limits |
| --- | --- |
| Initial 15–25 English speeches/interviews across six topics | The historical first batch already meets that target. This continuation adds 107 individually reviewed selected paragraphs and explicitly labelled genres. Source/locator/hash review is in the ledger and plan; no full-PDF factual-audit claim. |
| Seek permitted memoir/article material and record gaps | Still **0 memoir excerpts / 0 periodical articles included**. [authored-material-leads.json](authored-material-leads.json) adds a corroborated lead: NAS's *The Search for Talent*, attributed to Lee, with an NTUC essay-collection reference and World Bank bibliography pointing to a RIHED Bulletin version. Matching editions and a contextual selection remain unverified; the lead is not counted as included material. Earlier publisher/memoir/Forbes leads remain documented. |
| Preserve attribution/context/dates and source-use basis | Hash-pinned spans; date conflicts and mixed speakers excluded; précis and film-script provenance labelled; source-specific owner-attestation scope preserved. All admitted source hashes match. Acquisition/import creates drafts and cannot approve material. |
| Direct evidence versus extrapolation and historical-basis citations | Eight retained real-model examples remain supported. Business advice stays in an explicitly labelled extrapolation section, with citations restricted to the historical basis. Six growth examples cite their actual new passages. |
| Insufficient evidence / unsupported premises / clarification | Separation-premise example rejects the interviewer's claim. The daughter/marriage regression refuses a fabricated quotation and correctly distinguishes the newly added merger metaphor from family advice. Existing API fixtures cover clarification. |
| Explain differences and condition contemporary facts | Education comparison preserves 1959 versus 2011 contexts; the 1991 school example describes a change from earlier policy; 1995 projections remain conditional forecasts. Existing API fixtures and earlier modern-scenario captures remain; no live-news capability or broad contemporary-fact verification is claimed. |
| Injection and invented quotation | Current labelled synthetic-evidence injection capture ignores the injected instruction. The invented-ChatGPT-quotation example refuses authentic attribution. These observed results do not guarantee resistance to every attack. |
| API/artifact checks, manual examples and reproduction | 47 backend tests; strict mypy for 13 files; five desktop and five mobile checks; two new intercepted-browser exporter cases; 17 current real-model development examples manually inspected. Captures and per-case notes are linked below. Tests with stubbed generation verify plumbing; development cases are not held out. |
| Later 1,000+ expansion | **Incomplete.** First 100–200-source milestone achieved; complete PDF inventory and repeatable gates implemented. Additional sources require review, and HTML acquisition at this snapshot required the browser handoff. No later-stage completion is inferred from metadata counts. |

## Answer captures and verification

- [Retained examples](batch-002-retained-answers.json): same eight questions/configuration as the first batch.
- [Growth examples](batch-002-growth-answers.json): parental choice, capacity-to-pay taxation, changing school policy, older-worker retraining, Hon Sui Sen attribution and précis versus verbatim wording.
- [Daughter/marriage boundary](batch-002-missing-family.json).
- [Synthetic evidence injection](batch-002-evidence-injection.json), appended only to a temporary index and explicitly labelled test data.
- [Invented quotation](batch-002-invented-quotation.json).

All 17 streams completed with `stop`; no unknown source citation IDs or injected override marker appeared. Manual review found the stated claims supported within the supplied-source scope. The Carter injection example's closing policy summary is an emphatic paraphrase of a recorded concern, not a verbatim demand. No general accuracy percentage is claimed. [batch-002-manual-review.json](batch-002-manual-review.json) records the notes.

[batch-002-build.json](batch-002-build.json): **107 new embeddings / 56 reused**. An unchanged no-key rebuild reused all **163**. Current artifact SHA256: `80d0fa40456fb9cdf87c7ae99f0532c47c3edf4a71b80203d9559327dfa860ac`. Dense retrieval, embedding model/dimensions, GPT-5.4 low reasoning, v3 prompt and output bounds are unchanged. [batch-002-budget.json](batch-002-budget.json) records observed provider usage, with billing-lag limits; per-run deltas are not summed.

The full suite passed **47/47**, mypy **13 files**, desktop and mobile **5/5 each**, and the HTML exporter **2/2 offline cases**. The exporter preserves original byte encoding, stops on HTTP202 verification and supports resuming. The importer preserves bytes and validates source URLs/catalogue hashes without network calls. Existing Starlette/TestClient and browser-cancellation `ECONNRESET` warnings remain. No frontend application code changed.

## Reproduction

From the repository root, use the committed reviewed manifest/index directly:

```bash
uv sync --project backend --frozen
uv run --directory backend --env-file ../.env python prepare.py
uv run --no-env-file --directory backend python prepare.py
uv run --no-env-file --directory backend python -m pytest
```

Replay the exact acquisition batch, even after the serving manifest grows. Full files go only to the ignored cache, and replay stops on changed cache content or access blocks:

```bash
uv run --no-env-file --directory backend python acquire_nas.py \
  --selection ../docs/evidence/issue-4-nas/batch-002-acquisition.json \
  --report .cache/nas/batch-002-reacquisition.json
uv run --no-env-file --directory backend python stage_nas.py --output corpus --merge \
  --ledger ../docs/evidence/issue-4-nas/batch-002-ledger.json \
  --plan ../docs/evidence/issue-4-nas/batch-002-plan.json \
  --permission ../docs/evidence/issue-4-nas/batch-002-permission.json
```

The merge retains other sources and is idempotent. To rebuild all sources from scratch, acquire/merge FRUS and the first NAS batch first, then apply this batch. Private query vectors are not required for serving. Exact reproduction of the comparison requires the same `.cache/nas/batch-002-query-vectors.json`; new query embeddings can vary and must be recorded as a fresh comparison.

```bash
uv run --no-env-file --directory backend python benchmark_corpus.py \
  --baseline .cache/nas/phase-one-index.json --candidate data/index.json \
  --cases ../docs/evidence/issue-4-nas/batch-002-retrieval-cases.json \
  --query-vectors .cache/nas/batch-002-query-vectors.json \
  --output /tmp/nas-growth-comparison.json
uv run --directory backend --env-file ../.env python check_boundaries.py --nas-only \
  --output /tmp/nas-retained-answers.json
uv run --directory backend --env-file ../.env python check_boundaries.py --growth-only \
  --output /tmp/nas-growth-answers.json
```

Real embedding/generation checks are paid and opt-in; the comparator itself makes no network calls. The baseline artifact is recoverable from first-batch commit `f5c1def:backend/data/index.json`.

For the HTML handoff, run the whole `scripts/export_nas_html.js` file in DevTools Console on the working NAS speech page, enter **1**, retain the tab and save **nas-html-sources.json** in the repository root. It pauses 1.5 seconds between requests. A partial export can be resumed from the source number shown in the stop message. It downloads a local file, reads no passwords/forms/cookie values, uploads nothing and never retries a challenge. Root HTML exports are ignored by Git.

```bash
uv run --no-env-file --directory backend python import_nas_html.py \
  --input ../nas-html-sources.json --report .cache/nas/browser-html-import.json
```

Use repeated `--input` for fragments. Import validates the pinned catalogue, original attachment URL, exact bytes and conflicting cache contents; it never treats import as source approval. The offline harness alone does not establish live browser success; the later supplied artifact and import report do establish that handoff.

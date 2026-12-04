# NAS catalogue and initial source screening

This is a **partial catalogue and first-batch proposal**, not a completed archive inventory or permission to serve the material. Work continues issue #4 on `feat/issue-4-evidence-boundaries`. The existing serving corpus and index are unchanged.

## What is available

| Artifact | Purpose |
| --- | --- |
| [catalogue.csv](catalogue.csv) / [JSON](catalogue.json) | Spreadsheet-friendly metadata for the first 20 keyword results, including 7 exact Lee speaker matches and 13 other/uncertain-attribution records. |
| [proposed-first-batch.csv](proposed-first-batch.csv) | Six recommended candidates and one ceremonial reserve, ranked after representative PDF inspection. This does **not** yet reach the proposed 20–25-source batch. |
| [candidate-review.json](candidate-review.json) | Event dates, precise PDF hashes, page counts, reviewed locators, topic findings, extraction issues and attribution notes. No source quotations or full transcript text. |
| [permission-request.txt](permission-request.txt) | Ready-to-edit NAS enquiry with all seven exact records and separate processing, API, display and redistribution requests. Not sent. |
| [collection-status.json](collection-status.json) / [summary.json](summary.json) | Exact counts, query scope, provenance and blockers. |
| [search-page-001.json](search-page-001.json) | Saved successful reader export of the result-list metadata, for reproducible offline import. |

The keyword search displayed **1,989 matches**. This is not a count of verified English Lee statements. Only positions **1–20** were captured, and the sample is not random or representative of all results. There are 20 distinct record IDs, zero repeated IDs and zero shared document-number hints in this page. HTML and PDF versions of one record are grouped under that record; uncertain duplicates in future imports are flagged for review, not automatically discarded.

Seven linked PDFs were downloaded privately: **866,207 bytes, 51 PDF pages**, with text extracted using `pypdf 7.2.0` in an ephemeral environment. English passages, document headers and representative page boundaries were inspected in each. This is not a line-by-line audit or independent fact-check of every historical assertion. The PDF bodies and extracted text stay in ignored `backend/.cache/nas/pdfs/`; no NAS text or embeddings were admitted to the serving corpus or committed. Permission remains unresolved for all seven.

`document_number_hint` is derived from attachment paths, **not independently verified record-detail metadata**. It is never converted into a publication date. The result's covering date is recorded as the event date and checked against the PDF heading for the seven inspected candidates; publication dates remain unknown. Metadata eligibility means “worth inspecting,” not verified language, permitted use, or approval for serving. The interview is classified as an interview despite NAS's general Speech category.

## Proposed starting candidates

| Rank | Event / source | Content-based recommendation |
| --- | --- | --- |
| 1 | 2010-09-01, Seth Mydans interview | Strongest family/personal-life and ageing candidate; also political leadership. Preserve Q, Mr Lee and Mdm Yeong turns. Interviewer premises and attributed quotations need separate treatment. |
| 2 | 2005-04-28, World Ethics and Integrity Forum | Governance, corruption controls and historical institutional safeguards. Keep legal/institutional descriptions in their 2005 context. |
| 3 | 1999-12-28, SCCCI millennium dinner | Economics, workforce education/training and adapting to economic shocks. Strong substantive content; final fourth PDF page is footer furniture. |
| 4 | 2011-04-23, Tanjong Pagar Family Day | Useful education, bilingualism and talent-policy material. **The title did not reliably predict family-life content.** |
| 5 | 2009-07-01, CAAS / Changi Airport Group launch | Infrastructure, economic competition, restructuring and recovery. Prepared text, not independently verified as-delivered wording. |
| 6 | 2009-05-11, Narayana Murthy book launch | Entrepreneurship, governance and public benefit. This is Lee speaking about Murthy's book, not a Lee memoir/article. Separate the reported Manmohan Singh remark. |
| Reserve | 2010-08-13, Youth Olympic Flame / city celebration | Mostly ceremonial hospitality and civic values; five large-print pages contain only 2,473 extracted characters. Low priority for the main six-topic corpus. |

## Coverage and remaining selection work

| Requested area | Evidence in the inspected candidates | Remaining gap |
| --- | --- | --- |
| Governance | Ethics speech; Murthy/Changi institutional observations; Mydans political discussion | Add earlier and contrasting historical periods. |
| Geopolitics | Limited regional comparisons in the Mydans interview; the already-served licensed diplomatic records remain stronger here | Find substantive Lee foreign-policy speeches/interviews. Do not inflate this sample into broad coverage. |
| Education | SCCCI PDF pp. 1–3 (workforce learning); Family Day pp. 1–6 (universities, bilingualism, vocational paths) | Add earlier education-policy context and dated comparisons. |
| Economics | SCCCI, Changi and Murthy speeches | Add earlier development and changing economic contexts. |
| Family | Mydans PDF pp. 4–5 and 10 | Concentrated in one interview; seek independent additional sources. |
| Resilience | SCCCI adaptation/downturn passages; Mydans ageing/activity reflections | Keep personal interpretation separate from historical geopolitical/economic claims. |
| Memoirs / authored articles | None in this batch | Separate publisher/rights-holder sourcing remains necessary; none of these records is relabeled to fill the gap. |

Six recommended records cover only **1999–2011**. They are not a balanced final corpus. After more result metadata is available, select another 14–19 substantive, permitted sources for a 20–25-source starting corpus, prioritising earlier periods, geopolitics and additional family material. The ceremonial reserve should not be used merely to hit a count. Before serving, complete source-use review, inspect appropriate passages/boundaries, prepare the index offline, and rerun quality checks.

## Why the full inventory is pending

The normal browser request to NAS Advanced Search returned CloudFront **403 Request blocked**. The user independently reported that submitting Advanced Search did not navigate. At the user's direction, the existing keyword results were inspected through the public reader that had already returned page 1. Its raw HTML and public `search-result.min.js` confirmed the actual controls: `page-num`, `sort-by`, `dateStart` (oldest first), and `dateStart_DESC` (newest first). No pagination parameters were guessed.

Requests for sorted pages 1 and 2 then returned an **AWS human-verification challenge**, not result records. Further unattended collection stopped. No challenge was solved automatically, tokens/cookies were not extracted, and no complete pagination claim is made. A search for an independent official bulk metadata dataset did not locate a verified speech catalogue; that was a limited search, not proof none exists.

## Continue in your normal browser

The [browser exporter](../../../scripts/export_nas_catalogue.js) runs on the NAS search-results page already open in your browser. It uses normal same-origin result requests, waits three seconds between additional pages, and downloads metadata as a local JSON file. It sends no data to this repository, OpenRouter, or an outside collection service. It does not download PDFs. It stops on HTTP errors, missing counts, verification pages, shifted result ranges, or user cancellation, and saves completed pages as a partial export. It never marks records as approved evidence.

1. Open the [existing results page](https://www.nas.gov.sg/archivesonline/speeches/search-result?search-type=advanced&redirectedFrom=main&search-type=advanced&keywords=Lee+Kuan+Yew&keywords-type=all&max-display=20). Complete any verification manually. Confirm results are visible.
2. Open browser developer tools and the **Console**. Read [export_nas_catalogue.js](../../../scripts/export_nas_catalogue.js), then run its contents on that page.
3. Keep the tab open. Progress appears once per page. At 100 pages, the built-in delay alone is about five minutes; actual completion depends on site responses. To cancel, run `nasCatalogueExport.cancel()`.
4. The browser saves **nas-search-metadata.json**, including a completion flag or stop reason. If another verification page appears, keep the partial export; do not force retries or disable site protections.
5. Attach that JSON in this conversation. I can import it, check overlaps/missing ranges and duplicate candidates, and extend the shortlist. A partial export is still useful. The full archive remains unverified until the exported results are reconciled.

The exporter was checked **offline**, with all browser requests intercepted: a saved real 20-record page produced 20 records, a simulated next-page verification response stopped collection and saved only the completed page, and starting on page 2 preserved that page when fetching page 1 encountered verification. No full live browser export has been verified yet.

## Reproduce the local catalogue

From the repository root (no network or model calls):

```bash
uv run --no-env-file --directory backend python catalogue_nas.py \
  --input ../docs/evidence/issue-4-nas/search-page-001.json \
  --output ../docs/evidence/issue-4-nas
```

The importer also accepts the browser export. Additional saved reader exports can be supplied with repeated `--input` arguments. It groups repeated record IDs, merges attachment formats, flags shared document-number hints, rejects conflicting metadata or mismatched page counts, and keeps completeness explicitly partial pending independent reconciliation. Spreadsheet formula prefixes are escaped in CSV; JSON retains the original metadata. The generated catalogue/summary are reproducible; content-review notes and shortlist are manual review artifacts.

```bash
uv run --no-env-file --directory backend python -m pytest tests/test_catalogue_nas.py
uv run --no-env-file --directory backend mypy catalogue_nas.py
node --check scripts/export_nas_catalogue.js
```

The NAS request draft is ready for you to edit and submit through [NAS eRequest](https://www.nas.gov.sg/erequest/) or the permissions channel NAS specifies. Ask NAS to identify any other relevant rights holders, particularly for the interview. No request has been sent, and response time or approval is not assumed.

Verification: **31 backend tests passed**, strict Python typechecking passed for **9 files**, and JavaScript syntax checking passed. [Offline exporter checks](exporter-checks.json) record the saved-page and verification-stop cases plus agreement between browser-exported and earlier reader-exported metadata. No paid model calls were made for this sourcing continuation.


## Standards

Independent review found **0 documented-standard violations and 0 material smell findings**. The catalogue and private inspection cache remain separate from the serving corpus under ADR 0001; commit style follows AGENTS.md. A separately identified correctness concern about stale attachment-derived document hints was fixed and rechecked by both reviewers.

## Spec

Initial review found **2 helper defects** and the already-disclosed incomplete deliverables. Repeated records now derive document-number hints from all merged attachment links before duplicate grouping. A regression assertion failed before the fix and passed after it. The exporter now saves the visible page immediately, even when starting after page 1; an offline regression reproduced the lost-export bug, then verified a saved page-2 partial file after correction. Both fixes were independently rechecked.

The remaining specification finding is **partial inventory/selection**: 20 of 1,989 keyword matches and six recommendations plus one reserve, with weak historical spread/geopolitics breadth and unresolved use permission. The live full export remains unverified because pagination reached human verification. No scope creep, unauthorized publication or request sending was found.

Final review: **Standards 0 findings; Spec 1 remaining completeness finding**. The outstanding source/data access requirement prevents treating this as a completed full catalogue or accepted 20–25-source batch.

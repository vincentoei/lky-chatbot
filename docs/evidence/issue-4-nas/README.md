# NAS catalogue and source screening

The supplied browser export contains **57 consecutive pages, positions 1–1,140 of 1,989 keyword matches**. It reconciles to **1,140 distinct record IDs**, with **1,109 exact Lee speaker/attachment candidates** and 31 other/uncertain-attribution records. This is a metadata inventory, not 1,109 verified English sources or permission to serve them. The remaining **849 keyword matches / pages 58–100** are not collected. Completing pagination is no longer a phase-1 requirement; the existing catalogue is the agreed selection pool.

Current local corpus: **267 NAS historical sources / 287 reviewed passages**, plus the existing **5 FRUS sources / 15 passages**, totalling **272 sources / 302 passages**. The first NAS batch remains 21 sources; the PDF expansion adds 107 selected paragraphs and the HTML expansion adds 139. The owner confirmed NAS permission also covers additional sources; written terms remain uninspected. [pre-pr.md](pre-pr.md) records the current pre-PR check and two context clarifications; [batch-003.md](batch-003.md) preserves the expansion acceptance matrix. [phase-one.md](phase-one.md) preserves the first-batch snapshot. The owner subsequently accepted the current corpus as sufficient: 1,000+ expansion is optional future work, not an issue #4 or PR requirement.

All 939 eligible PDF records are accounted for in the existing catalogue: 21 were already in the corpus and 918 additional candidates were processed. Only reviewed selections are admitted. The owner supplied all 170 HTML-only records through the working browser session. Offline import succeeded; 139 selected paragraphs are admitted and 31 records are deferred. The server still receives a verification challenge, and does not retry it. A catalogue record, a downloaded file and an admitted source remain different counts.

## Files

| Artifact | Purpose |
| [batch-003.md](batch-003.md) | Current per-criterion evidence, HTML review, comparison and remaining work. |
| [batch-002.md](batch-002.md) | Historical 133-source PDF growth milestone. |
| [expansion-inventory.json](expansion-inventory.json) | Complete PDF inventory, HTTP202 challenge diagnosis and separate admission counts. |
| [batch-002-ledger.json](batch-002-ledger.json) / [plan](batch-002-plan.json) / [decisions](batch-002-decisions.json) | 107 admitted selections and reasons the other 43 candidates remain outside this batch. |
| [batch-002-comparison.json](batch-002-comparison.json) | Same-query baseline/candidate retrieval and isolated local resource measurements. |
| [expansion-permission.json](expansion-permission.json) | Owner confirmation extending NAS use beyond the first 21. |
| [authored-material-leads.json](authored-material-leads.json) | New essay/periodical-reprint lead, not counted as included material. |
| --- | --- |
| [catalogue.csv](catalogue.csv) / [JSON](catalogue.json) | All 1,140 records, including dates, URLs, formats, review flags and duplicate candidates. |
| [proposed-first-batch.csv](proposed-first-batch.csv) | The selected 21 records, chronological, with the owner-reported permission status. |
| [candidate-review.json](candidate-review.json) | Ledger for 23 private PDFs: 21 recommendations, one ceremonial reserve, one exclusion pending explicit clearance. Hashes, reviewed locators, topics and attribution/extraction notes; no transcript text. Current use status is separate from initial screening. |
| [duplicate-candidates.json](duplicate-candidates.json) | One possible duplicate/revision pair; neither record dropped. |
| [deferred-leads.json](deferred-leads.json) | Historical lead; the memoir-launch speech is now admitted in batch003, still not a memoir excerpt. |
| [permission-status.json](permission-status.json) | Owner confirmation, exact 21-record scope and uninspected-written-terms limitation. |
| [permission-request.txt](permission-request.txt) | Historical unsent draft, retained for provenance or later batches. |
| [passage-plan.json](passage-plan.json) / [review](passage-review.json) | Pinned character spans, page locators, turn/context notes and selected-text hashes for all 21 sources. |
| [phase-one.md](phase-one.md) | Current acceptance evidence and verification, with build and real-model captures linked. |
| [collection-status.json](collection-status.json) / [summary.json](summary.json) | Collection status is current; summary is the immutable importer output at catalogue-discovery time. Its zero approvals are not current serving admissions. |
| [search-pages-001-057.json](search-pages-001-057.json) | Archived copy of the user-supplied metadata export; root input untouched. |
| [search-page-001.json](search-page-001.json) | Earlier reader export, retained as historical provenance and not counted twice. |
| [exporter-checks.json](exporter-checks.json) | Offline regression results; no live page-58 success claim. |

The user export SHA256 is `387dba03dd5ad215d3d23d6439eb36439a1c2ba3d52116b9c54278ab7f5efe24`. Its run was 2026-12-04 03:55:59–03:59:01 UTC. Each of the 57 ranges contains 20 records, agrees on total 1,989, and follows the preceding range. There are no repeated record IDs or shared attachment URLs. Two IDs match the same title/speaker/date for the Yoshinori Imai/NHK interview, Part I, 18 December 1999, but have different HTML attachment URLs. That is a **candidate duplicate or revision**, not a confirmed duplicate; content comparison remains pending and both are retained.

## Why it stopped and what changed

The saved run says **`Incomplete record metadata. Stopping.`** This was the exporter's strict check for a title element and a date formatted exactly as `dd/mm/yyyy`, when attempting page 58. It was not a 1,140-record limit or a reported rate limit. The failed page was not saved, so the exact offending field/record cannot be identified from this file.

A minimal offline fixture reproduced the same message when the next page had a missing date. Other plausible triggers were a missing title element or an incomplete/different result item. No live inspection of the failed page is claimed. Export schema **v2** retains structured fields including raw covering dates and missing titles/links. The importer leaves absent dates unknown, converts recognized month/year dates without inventing a day, and flags unparsed ranges. Available checkbox UUIDs are validated and retained even when a record link is missing; genuinely unidentified rows receive explicitly unresolved internal placeholders. Missing links remain flagged and no NAS link is fabricated. Incomplete metadata never becomes approved evidence.

HTTP errors, human-verification pages, shifted result ranges and count mismatches still stop collection and save available pages. The new start-page prompt supports resuming at **58**. The visible page is also retained as useful overlap. `catalogue_run.completed` means the **requested range** was fetched, not that the whole archive or every field is verified. The importer keeps completeness partial pending independent reconciliation.

Earlier server-side CloudFront 403 and reader-side AWS verification responses are distinct from the metadata-validation stop in this successful user export. No challenge is solved automatically.

## Proposed batch and coverage

The CSV gives all 21 sources and links; the review ledger gives their exact page locators and cautions. Current selected-passage topic counts and owner-reported use basis are in phase-one.md; the screening counts below describe the earlier broader private inspection. The batch adds early civil-service/teachers' speeches (1959), democracy/separation/small-state material (1964–68), education and regional-power lectures (1971–73), women's employment/family policy (1975), labour adaptation (1976), ASEAN cooperation (1982), and Hong Kong/East Asia lectures (1992–95) to the six earlier recommendations from 1999–2011.

Overlapping topic counts are governance **11**, geopolitics **9**, education **6**, economics **13**, family **2**, resilience **8**. These are manual screening labels, not retrieval or answer-quality scores. Family is concentrated in a 1975 policy speech and a 2010 personal interview with very different contexts. Memoir excerpts and Lee-authored articles remain **absent**. A speech about a book is not relabeled to fill that gap.

There are **23 private PDFs, 364 pages, 2,237,946 bytes**, extracted locally with `pypdf 7.2.0` without model calls. Representative English passages, headers and boundaries were inspected for the 21 recommendations and the ceremonial reserve. This is not a line-by-line independent audit of 364 pages. The 21-source proposal spans **266 PDF pages**.

The Youth Olympics remarks remain a low-priority ceremonial reserve. The 1978 bilingualism discussion is excluded pending explicit clearance: its header says **NOT FOR GENERAL RELEASE** and identifies a translation from Mandarin. Only the header was manually reviewed for that exclusion. Its 93-page length and public download do not resolve permitted use. Full PDFs and page-text caches remain in ignored `backend/.cache/nas/`. Selected text from the accepted 21 and their real embeddings are now in the serving corpus/index on the owner-reported permission basis. Neither the reserve nor excluded record is included.

Important screening findings:

- The 1964 democracy document's filename says `lky/1960`; heading, final date and NAS covering date identify **16 August 1964**. The filename is not the event year.
- The 1966 talk occurred **15 June**; its final issue line says **18 June**. Q&A starts on PDF page 27 and must retain question/answer boundaries.
- The 1965/1967 interviews contain interviewer premises and conditional answers. They must not be flattened into Lee's endorsements or unconditional predictions.
- The 1973 Lecture I date is from NAS covering metadata; the checked PDF heading identifies author/lecture without a full event date. Date provenance stays explicit.
- The 1975 gender/family statements are dated views. Statistical appendices need separate table checks. The 1976 Family and Trade Union title chiefly leads to labour/economic material, not personal-family advice.
- The 1992 lecture quotes a 1970 address; the 1995 speech makes conditional 2020/2025 forecasts. Preserve both historical dates and qualifications.
- Some final pages contain only filename/date furniture. Large-print page count is not substantive length. These initial screening notes preceded passage construction; passage-plan.json now defines the actual selected serving excerpts.

`document_number_hint` is attachment-derived, not independently checked record-detail metadata or a publication date. Catalogue covering dates are event metadata; publication dates stay unknown. Candidate selection does not itself change permission status; the later owner confirmation is recorded separately.

## Historical resume instructions (optional; collection stopped)

The owner agreed that the 1,140-record catalogue is sufficient for the first batch. The second export saved only the already-known page 1 before a missing-counts response. Its response body was not captured, so verification is possible but unconfirmed. No further Console run is requested; the instructions below are retained only for optional later discovery.

1. Open the normal [NAS results page](https://www.nas.gov.sg/archivesonline/speeches/search-result?page-num=1&search-type=advanced&keywords=Lee+Kuan+Yew&sort-by=&thesaurus=Off&keywords-type=all&max-display=20), with results visible. Complete any site verification manually.
2. Run the **updated** [export_nas_catalogue.js](../../../scripts/export_nas_catalogue.js) in DevTools Console.
3. At the start-page prompt, enter **58**. Keep the tab open. It skips requests for pages 1–57, apart from saving the page already visible in the browser. Requests are spaced by three seconds.
4. Save **nas-search-metadata-from-58.json** alongside the original file in the repository root or attach it here. Keep the original export.
5. If verification appears, retain the partial export; do not force retries or disable protections. To cancel, run `nasCatalogueExport.cancel()`.

The filename distinguishes the fragment from the first export. Six offline intercepted-browser cases cover sparse dates/titles, verification stops, keeping an already-visible later page, and skipping earlier pages during resume. Live page-58 collection remains unverified and is not required to finish this first batch.

## Reproduction

From the repository root, with no network or model calls:

```bash
uv run --no-env-file --directory backend python catalogue_nas.py \
  --input ../docs/evidence/issue-4-nas/search-pages-001-057.json \
  --output ../docs/evidence/issue-4-nas
```

To combine a resumed fragment for reconciliation:

```bash
uv run --no-env-file --directory backend python catalogue_nas.py \
  --input ../nas-search-metadata.json \
  --input ../nas-search-metadata-from-58.json \
  --output /tmp/nas-combined
```

Legacy reader/first-browser exports and structured v2 exports are supported. The importer merges repeated IDs and formats, flags possible duplicate/revision records by hints, attachment URLs or normalized title/speaker/date, retains unknown/partial dates, and rejects conflicting metadata/counts. CSV formula prefixes are escaped; JSON retains original metadata. The archived root export is unchanged.

```bash
uv run --no-env-file --directory backend python -m pytest tests/test_catalogue_nas.py
uv run --no-env-file --directory backend mypy catalogue_nas.py
PLAYWRIGHT_BROWSERS_PATH=/tmp/lky-playwright node scripts/check_nas_exporter.cjs
```

The [NAS permission request](permission-request.txt) is an unsent historical draft. The owner subsequently confirmed NAS permission for the first 21; [permission-status.json](permission-status.json) records the attestation and its scope. No agent-to-rights-holder communication or direct inspection of written terms is claimed.

Earlier catalogue verification, before NAS integration: **34 backend tests passed**, strict Python typechecking passed for **9 files**, and all **6 offline browser exporter cases passed**. The exact 57-page user input re-imported successfully, all 23 private PDF hashes matched the ledger, the proposed CSV contained 21 recommendations, and the original root export and serving-index SHA256 were unchanged. A constructed v2 overlap also reconciled with the full legacy input to the same 1,140 records. No paid model calls were made.


## Earlier catalogue review — Standards

Independent review found **0 documented-standard violations and 0 material smell findings**. The catalogue remains offline metadata, distinct from the permitted serving corpus under ADR 0001. Intentional local files and the original root export were excluded from commits.

## Earlier catalogue review — Spec

Review confirmed the counts, source/ledger links and dates, topic/page/byte totals, unchanged root/export hashes, and unsent permission draft. One new P2 was found: the importer ignored a captured checkbox UUID when a title/link was missing. The fix validates and retains that ID, preserves its provenance and missing-link flag, and keeps review eligibility conservative. A CLI-level regression failed before the fix and passed after it; independent review rechecked the correction.

At that earlier snapshot, the review disclosed 849 uncollected matches, unverified live resume, unresolved use of the 21 and absent memoir/article categories. The later scope decision makes full pagination optional; the owner confirmation and first-batch integration are documented in phase-one.md. Memoir/article categories remain absent. The later bounded expansion is complete at the owner-accepted current corpus; its former 1,000+ target is retired.

Earlier review result: **Standards 0 findings; Spec 2 gaps at that snapshot**. See phase-one.md for the current continuation and review results.

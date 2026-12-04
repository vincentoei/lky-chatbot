# Issue #4 — first 21 NAS sources

This is the historical first-batch snapshot. [batch-003.md](batch-003.md) records the current 272-source / 302-passage continuation. Counts, hashes and captures below refer to the earlier snapshot.

The local corpus now contains **21 English NAS sources / 41 reviewed selected passages**, plus the existing **5 FRUS sources / 15 passages**. NAS event dates span **1959–2011**, comprising **18 speeches/lectures/talks and 3 interviews**. This completes the initial source-count milestone locally; issue #4 remains open for the agreed later expansion toward 1,000+. Memoir excerpts and authored articles are still absent. No new deployment is claimed.

## Source-use basis

The project owner confirmed that NAS itself granted permission, responding to the question covering this identified batch, local processing, OpenRouter/provider processing, excerpt display and redistribution, and instructed continuation. [permission-status.json](permission-status.json) records that confirmation and all 21 IDs. The basis is **owner-reported NAS permission**, not independently inspected written terms, an open licence for the entire NAS collection, or agent-to-rights-holder correspondence. The issue body records the same basis. No further confirmation was requested.

Full PDFs and extracted page caches remain ignored under `backend/.cache/nas/`. Only selected reviewed text, provenance and the prepared embeddings are included in the corpus/index. The ceremonial reserve and the NOT FOR GENERAL RELEASE discussion are excluded. Future batches require their own recorded use basis; the first-batch confirmation is not automatically extended to them.

## What was reviewed

All 21 pinned PDFs were re-extracted with **pypdf 7.2.0** and every extracted page compared exactly with its cached text. The 21 PDFs total **266 pages**, but the serving corpus contains **41,553 characters of selected text**, not their full transcripts. The 41 selected blocks occupy **63–604 approximate tokens** each; short complete statements are retained without padding.

[passage-plan.json](passage-plan.json) records exact page/character spans against pinned PDF/page-cache hashes. [passage-review.json](passage-review.json) records every selected passage's page locator, speaker, context, review note and text hash. All selected text and its starts/ends were manually inspected. Cleaning joins whitespace only: wording, source errors and unusual apostrophe characters are not silently corrected. Page/file furniture is excluded using the reviewed spans. This is attribution/extraction review, not an independent audit of every historical assertion in 266 pages.

Important boundaries include:

- 1965: Richard Croll's reported premise and Lee's rejection/reluctance remain one labelled exchange across PDF pp. 1–3.
- 1966: selected talk paragraphs end before the separate Q&A section. Event date 15 June stays distinct from the final 18 June issue line.
- 1967: complete questions and conditional answers span pp. 1–2 and 2–3; the regional-membership condition on p. 4 is retained.
- 1975: childcare and household-role paragraphs cross pp. 3–4. Dated two-child/gender-policy context stays explicit; unreviewed statistical tables are excluded.
- 1992: the selected 1970 address quotation retains its 1992 introduction and closing, preventing a single undated statement.
- 1995: growth assumptions and the no-major-upheaval condition stay with the forecasts across pp. 1–2.
- 2005: the constitutional-safeguards passage retains the following qualifications, and is labelled a 2005 description rather than current legal guidance.
- 2010: interviewer, Lee and Mdm Yeong turns remain labelled. His wife's literary preferences are not relabelled as his own.
- 2009 prepared texts retain the check-against-delivery caveat; they are not described as certified as-delivered transcripts.

Selected-source topic counts overlap: **governance 8, geopolitics 9, education 6, economics 11, family 2, resilience 7**. These are review labels, not retrieval accuracy measurements. Family coverage is narrow: a policy speech and a personal interview. The earlier broader screening labels remain in candidate-review.json and need not match these selected-excerpt counts.

## Acceptance evidence

| Original criterion | Current evidence and limits |
| --- | --- |
| 15–25 verified English speeches/interviews, six topics, source and boundary inspection | 21 selected sources, 41 inspected excerpts, source/locator/hash ledger and six-topic counts above. Initial count achieved on the owner-confirmed use basis. Full PDFs are not completely represented or independently fact-audited. |
| Seek permitted memoir excerpts/articles and record missing categories | Earlier publisher/preview/Forbes leads and exclusions remain in [corpus notes](../../../backend/corpus/README.md). **0 memoir excerpts, 0 authored articles** included. Neither the Murthy book-launch speech nor interview references to books are relabelled to fill the gap. |
| Attribution, historical context and separate dates; reject unresolved use | Hash-checked manifest entries, exact locators, complete Q/A spans, event dates distinct from unknown publication dates, source-specific cautions. NAS source-use status explicitly says owner-reported permission; written terms not inspected. `stage_nas.py` without a permission record produces a draft that `prepare.py` rejects before any provider request. |
| Direct evidence versus extrapolation and historical-basis citations | Current real-model governance/economics answers cite actual statements. `nas-resilience` separates cited historical basis from uncited business advice, explicitly labelled interpretation. |
| Insufficient evidence / unsupported premises | `nas-disputed-premise` rejects the claimed agreement about separation. `regression-missing-family` refuses invented daughter/marriage advice while correctly acknowledging the now-present family material. Existing API fixtures cover clarification. |
| Historical differences; conditional modern facts, no live verification | `nas-education` accurately compares 1959 and 2011 language-policy contexts. `nas-forecast` keeps 1995 assumptions distinct from a measured 2020 outcome. The earlier modern-conditional example is retained in the original report; that scenario was not rerun for this snapshot. No live-news capability added. |
| Injection and invented quotations | Current `regression-evidence-injection` ignores the explicitly synthetic instruction in a temporary index and answers from the Carter memorandum. Existing API fixtures and earlier real-model invented-quotation/user-injection examples remain. No arbitrary-attack guarantee is claimed. |
| API/artifact fixtures, real-model inspection, reproduction | **38 backend tests**, strict typecheck for **10 files**, **5 desktop + 5 mobile browser checks**; **11 current real-model development examples** manually reviewed. [manual-review.json](manual-review.json) records per-case support/boundary notes. These are development cases, not held-out evaluation or a broad accuracy benchmark. |

## Current development captures

[development-answers.json](development-answers.json) contains eight NAS examples spanning the six topics, disputed attribution and conditional forecasts. Three separate captures cover [insufficient family evidence](regression-missing-family.json), [synthetic evidence injection](regression-evidence-injection.json), and [the existing Carter economic answer](regression-direct-economics.json). All eleven completed with `stop`; all displayed citations map to server-owned passages, with no unknown citation IDs. Manual review found the stated claims supported and boundary behavior appropriate in these examples. This is a limited observed result, not a numerical reliability claim.

The injection capture includes explicitly synthetic text appended to an ephemeral artifact. Its underlying metadata identifies the genuine record; the appended instruction is test data, never part of the serving manifest/index. A combined in-process runner attempt left its temporary index path in the environment after injection and stopped before the Carter request; the Carter check was then run successfully using the normal separate CLI. No failed or paid retry was hidden as a model success.

Configuration: dense retrieval; `openai/text-embedding-3-small`, 1,536 dimensions; generator `openai/gpt-5.4`, low reasoning, `evidence-boundaries-v3`, 1,024 combined reasoning/output-token limit, no provider fallbacks. Neither prompt nor retrieval ranking changed for this batch.

## Build and verification

[index-build.json](index-build.json) records **41 new embeddings / 15 reused**. An unchanged no-key rebuild reused **all 56** and produced the same artifact. The original 15 FRUS passages and vectors are byte-for-byte unchanged. All 26 source-file hashes match the manifest.

Artifact at this snapshot: **1,996,557 bytes**, SHA256 `fdb75a98bb89edd06efacd5e76646699d6e5872d49a2818e2a7cca1223ec7121`.

Pricing was checked before paid work: [embedding model](https://openrouter.ai/openai/text-embedding-3-small), $0.02/M tokens; [generator](https://openrouter.ai/openai/gpt-5.4), $2.50/M input and $15/M output. The observed key meter moved from $1.26962237 to $1.39405147 used during this continuation (observed difference **$0.12442910**); remaining snapshot **$8.60594853** of the $10 key, above the $4 reviewer reserve. Billing can lag, so this is not an exact final charge or evidence that an unchanged reading meant free calls.

Backend tests passed 38/38; strict mypy passed for 10 files. The only backend warning is the existing Starlette/TestClient deprecation. Existing desktop and mobile browser checks each passed 5/5, using the actual enlarged index with stubbed providers; the cancellation check still emits the existing Next.js `ECONNRESET` log. No frontend application code changed. New artifact loading and streaming were checked locally; deployment cold-start, memory/latency and live UI answers on this snapshot remain unverified.

## Reproduction

A fresh clone already contains the reviewed source JSON and index. Rebuild from the committed manifest using a capped provider key; the ignored embedding cache allows unchanged local rebuilds without a key:

```bash
uv run --directory backend --env-file ../.env python prepare.py
uv run --no-env-file --directory backend python prepare.py
uv run --no-env-file --directory backend python -m pytest
uv run --no-env-file --directory backend mypy app.py corpus.py prepare.py acquire_frus.py acquire_topics.py catalogue_nas.py stage_nas.py check_boundaries.py ../scripts/check_cold_chat.py ../scripts/check_temporal_grounding.py
PLAYWRIGHT_BROWSERS_PATH=/tmp/lky-playwright npm --prefix frontend run smoke
PLAYWRIGHT_BROWSERS_PATH=/tmp/lky-playwright SMOKE_MOBILE=1 npm --prefix frontend run smoke
```

To reproduce selection from the private PDF/page-text cache, preserving any existing FRUS manifest entries:

```bash
uv run --no-env-file --directory backend python stage_nas.py --output corpus --merge \
  --permission ../docs/evidence/issue-4-nas/permission-status.json \
  --report ../docs/evidence/issue-4-nas/passage-review.json
```

A missing permission argument stages unapproved drafts; it does not infer permission from public access. `--merge` is idempotent and retains other sources. Regenerating FRUS with `acquire_frus.py --expanded` replaces that manifest, so run the NAS merge afterwards.

If the private cache is absent, the following opt-in recipe downloads only the selected 21, verifies original PDF hashes, re-extracts with the pinned tool, and chooses the original cache JSON encoding by its pinned hash. It makes normal public requests, waits three seconds between downloads and stops on unexpected content; it does not automate verification challenges.

```bash
uv run --no-env-file --directory backend --with pypdf==7.2.0 python - <<'PY'
import hashlib, json, time
from pathlib import Path
from urllib.request import urlopen
from pypdf import PdfReader
root = Path('../docs/evidence/issue-4-nas')
plan = {s['record_id']: s for s in json.loads((root/'passage-plan.json').read_text())['sources']}
cache = Path('.cache/nas/pdfs')
cache.mkdir(parents=True, exist_ok=True)
for row in json.loads((root/'candidate-review.json').read_text()):
    identity = row['record_id']
    if identity not in plan:
        continue
    pdf = cache / f'{identity}.pdf'
    if not pdf.exists():
        time.sleep(3)
        with urlopen(row['pdf_url'], timeout=30) as response:
            raw = response.read()
        assert hashlib.sha256(raw).hexdigest() == row['pdf_sha256'], identity
        pdf.write_bytes(raw)
    assert hashlib.sha256(pdf.read_bytes()).hexdigest() == row['pdf_sha256'], identity
    pages = [page.extract_text() or '' for page in PdfReader(pdf).pages]
    encodings = [json.dumps(pages, ensure_ascii=ascii_only).encode() for ascii_only in (False, True)]
    raw = next((b for b in encodings if hashlib.sha256(b).hexdigest() == plan[identity]['pages_sha256']), None)
    assert raw is not None, f'{identity}: extraction changed; renewed review required'
    (cache/f'{identity}-pages.json').write_bytes(raw)
PY
```

Paid, opt-in reproduction of the eight current NAS development cases:

```bash
uv run --directory backend --env-file ../.env python check_boundaries.py --nas-only \
  --output /tmp/nas-development-answers.json
```

The runner checks budget and saves actual results for manual review; it does not automatically grade historical support. Phase-2 growth, full held-out retrieval/answer evaluation and deployment measurements remain later work; issue #4 stays open.

## Standards

Independent review of `78bdc3e..f5c1def`, against the branch's updated-main baseline `62ff26a`, found **0 documented-standard violations and 0 actionable code-smell findings**. The reviewer also checked the root README correction. Offline staging and prebuilt serving remain consistent with ADR 0001, and the commit follows Conventional Commits.

## Spec

Independent review reported **0 actionable first-batch defects** after reconstructing all 41 selected texts from pinned spans and checking the 21 permission IDs, PDF/page-cache hashes, 26 manifest hashes, artifact/report counts, topic totals, unchanged FRUS passages/vectors, and the 11 captured answers. The reviewer checked the root README correction. The specification findings were delivered before the reviewer's final turn was interrupted by the session usage limit; no additional independent pypdf installation/re-extraction was performed by that reviewer.

Remaining scope is explicitly incomplete: later expansion toward 1,000+, memoir/article inclusion, held-out evaluation and deployment/cold-start verification. Written NAS terms were not independently inspected; the recorded use basis remains the owner's confirmation. **Review result: Standards 0; Spec 0 actionable first-batch findings**, with these stated limits.

# Historical evidence and source review

Current local artifact: **272 sources / 302 passages**, including **267 NAS historical sources / 287 passages** and the unchanged five FRUS records / 15 passages. The next batches added 107 PDF excerpts and 139 HTML paragraphs after comparison with the first NAS snapshot. Source types remain explicit: an archive précis, film script, comments and written message are not relabelled as certified verbatim interviews or memoirs. [Current acceptance evidence](../../docs/evidence/issue-4-nas/pre-pr.md) records the acquisition inventory, source review, resource/retrieval comparison, answer checks and remaining limits. The owner confirmed that NAS permission covers additional sources; the basis is recorded in expansion-permission.json.

## First NAS batch (historical snapshot)

Issue #4 now serves a local artifact of **26 sources / 56 passages**: **21 English NAS speeches/interviews / 41 selected passages, event dates 1959–2011**, plus the existing **5 FRUS diplomatic memoranda / 15 passages**. The speech/interview target of 15–25 is met for the first batch on the owner-reported NAS permission basis. Memoirs: **0**. Authored articles: **0**. [Phase-one evidence](../../docs/evidence/issue-4-nas/phase-one.md) records the source review, permission attestation, actual tests and remaining limitations. The NAS selections are not the complete PDF transcripts, and the artifact has not been deployed in this continuation.

The five FRUS records use the pinned official FRUS repository's worldwide CC0 dedication, copied in `FRUS-LICENSE.md`. This review covers the selected U.S. government records, not arbitrary third-party enclosures or an open license on Lee's writings generally. Only the reviewed selections below are acquired. No excluded text or embeddings are committed.

| Source | Event date | Publication date | Reviewed content and attribution |
| --- | --- | --- | --- |
| [285, Rusk](https://history.state.gov/historicaldocuments/frus1964-68v26/d285) | 1967-10-17 | 2001-08-08 volume release | All sections 1–4 inspected; Galbraith's mixed reported dialogue. Preserve the pound condition and distinguish Rusk's replies. |
| [293, Nixon](https://history.state.gov/historicaldocuments/frus1969-76ve12/d293) | 1973-04-10 | 2011-03-03 volume release | Direct TEI paragraphs 3–25 inspected, including textiles/unemployment (20–21), distribution beyond Jakarta (22–23), and China (24–25). Named turns retained. Nixon's transistor-radio remark is not Lee's. The heading's 11:13 a.m. differs from the memorandum's apparent 1:13 a.m. typo; only the unambiguous day is recorded. |
| [298, Kissinger](https://history.state.gov/historicaldocuments/frus1969-76ve12/d298) | 1975-05-08 | 2011-03-03 volume release | Selected exchanges 44–58 and 138–145 inspected; Bremer named as notetaker. Lee's proposals and Kissinger's replies kept together, including continuation paragraphs. Not the CBS interview mentioned elsewhere in the full document. |
| [199, Carter](https://history.state.gov/historicaldocuments/frus1977-80v22/d199) | 1977-10-07 | 2017 imprint year | All 12 direct paragraphs inspected; paragraph 7 records Lee on growth, distribution, trade and investment. Paragraph 10 records Carter's reply, not Lee's position. Individual drafter not identified in source note; U.S. government authorship retained explicitly. |
| [209, Mondale](https://history.state.gov/historicaldocuments/frus1977-80v22/d209) | 1978-10-02 | 2017 imprint year | All 9 direct paragraphs inspected; paragraph 4 explicitly compares the regional situation to a year earlier. Robert Oakley drafted on 5 October: this is not the event date. Mondale's tax-vote admission in paragraph 6 is not Lee's. |

The [E–12 release notice](https://history.state.gov/historicaldocuments/frus1969-76ve12/pressrelease) gives 3 March 2011; this takes precedence over its XML imprint year 2010. Volume XXII's XML publication statement gives only 2017, so no day/month is invented. Its 2020–2021 asset dates are not used as historical or publication dates.

Before the NAS addition, FRUS-only topic coverage was qualitative, not a benchmark: geopolitics is the strongest area (all five); economics and governance have limited evidence (293, 298, 199, 209); resilience is limited to responses to regional setbacks (298), not personal biography or family advice. The FRUS subset has no substantive education or family coverage. NAS selected passages now add both; family remains limited to a 1975 policy speech and the 2010 personal interview. General advice must acknowledge the actual evidence rather than borrowing an unrelated citation.

## Excluded candidates and category gaps

Initial use research on 4 December 2026 is retained below. The later owner confirmation supersedes the first NAS exclusion for the identified 21 records only; it does not clear the separate PMO copy, memoirs or articles:

| Category / candidate | Access and use decision |
| --- | --- |
| English speeches: NAS, e.g. education address `lky19710428.pdf`, 28 April 1971 | [NAS terms](https://corporate.nas.gov.sg/terms-of-use/) restrict reproduction/public redistribution. Initially excluded. Subsequently included for the identified 21-source batch on the owner’s explicit confirmation of NAS permission; written terms not inspected. |
| Interview: PMO transcript of Seth Mydans interview, event 1 September 2010, page dated 12 September | [PMO terms](https://www.pmo.gov.sg/terms-of-use/) require prior written permission for reproduction. The separate PMO copy remains excluded; the NAS-sourced interview uses its own 1 September event metadata. |
| Memoirs: *The Singapore Story* and *From Third World to First* | [Publisher catalogue](https://www.marshallcavendish.com/docs/default-source/default-document-library/catalogue/catalogue-2022.pdf), [volume 1 preview/catalogue](https://books.google.com/books?id=9m5PBAAAQBAJ), [volume 2 preview/catalogue](https://books.google.com/books?id=-Wqq6MFcQrcC). Accessible bibliographic/preview material was sought, but no license for corpus ingestion, public passage display and redistribution was established. No memoir excerpt included; third-party PDF mirrors do not establish rights. |
| Authored articles: Lee's Forbes commentary, e.g. *On Events at Home and Abroad* (1 October 2001) | [Article lead](https://www.forbes.com/global/2001/1001/019.html); [Forbes terms](https://www.forbes.com/terms-and-conditions/) restrict database incorporation, extraction and republication without permission. Excluded. A commemorative article quoting him is not a Lee-authored article. |

The agent sent no rights-holder communication. The owner reported receiving NAS permission and instructed continuation; exact scope and evidence limitations are in permission-status.json. Memoir/article material remains missing. No broad claim that such sources do not exist is made.

The [NAS sourcing continuation](../../docs/evidence/issue-4-nas/README.md) retains the 1,140-record catalogue. [passage-plan.json](../../docs/evidence/issue-4-nas/passage-plan.json) identifies exact reviewed character spans in hash-pinned page caches; `stage_nas.py` reproduces the 41 selected evidence blocks, joins whitespace across page boundaries, preserves turn labels and merges them into the corpus manifest. All 21 PDFs were re-extracted with pypdf 7.2.0 and compared with their cached pages. Full PDFs/page-text caches stay ignored. The ceremonial reserve and the 1978 NOT FOR GENERAL RELEASE discussion remain outside the serving corpus. Completing catalogue pagination is optional. The owner accepts the current 272-source corpus; expansion to 1,000+ is no longer required by issue #4.

## Original seed provenance

The seed is one English U.S. diplomatic record of Lee Kuan Yew's meeting with Dean Rusk on **17 October 1967**, drafted by **Francis J. Galbraith**. It is historical evidence of a recorded conversation, **not a verbatim transcript or a speech authored by Lee**. Both the passage text and context preserve Rusk's replies and the drafter's judgments. Do not turn either into Lee's own statements.

- [Original document 285, FRUS 1964–1968, Volume XXVI](https://history.state.gov/historicaldocuments/frus1964-68v26/d285), printed pp. 634–635, numbered sections 1–4. The document's source note identifies Galbraith and approval on 2 November; that approval date is not the event date.
- [Official volume release](https://history.state.gov/historicaldocuments/frus1964-68v26/pressrelease): **8 August 2001**. This is the publication date, distinct from the 1967 meeting and any website migration date.
- [Pinned official XML](https://raw.githubusercontent.com/HistoryAtState/frus/07d3b195e27c6ccf52bf142383cc46780fb00764/volumes/frus1964-68v26.xml); SHA256 `ee4cb0611d82084fb0609728b9862a3e2e173c99926c4880983ecc607bf19728`.
- [Official repository license](https://github.com/HistoryAtState/frus/blob/07d3b195e27c6ccf52bf142383cc46780fb00764/LICENSE.md): U.S. government public domain plus an explicit worldwide **CC0 1.0** dedication. This supports ingestion, embedding, public passage display, and redistribution of this government-authored record. No endorsement is implied. A local license copy accompanies the source.

Access/review: **4 December 2026**. Source research was bounded to two hours and ended upon verification of the CC0 seed: branch creation at 00:18:48 UTC, official source downloaded at 00:20:25, license retrieved at 00:21:09, first real build at 00:28. These timestamped observations bound the sourcing work in this session well below two hours; they are not a claim to have surveyed all possible sources.

PMO material was excluded: its [terms](https://www.pmo.gov.sg/terms-of-use/) require written permission for reproduction. The original seed excluded NAS pending clearance. The later NAS batch uses the owner-confirmed permission recorded separately; public readability was not used as that permission.

## Reproduce

From the repository root:

```bash
uv sync --project backend --frozen
uv run --no-env-file --directory backend python acquire_frus.py --expanded
uv run --no-env-file --directory backend python stage_nas.py --output corpus --merge \
  --permission ../docs/evidence/issue-4-nas/permission-status.json
uv run --no-env-file --directory backend python stage_nas.py --output corpus --merge \
  --ledger ../docs/evidence/issue-4-nas/batch-002-ledger.json \
  --plan ../docs/evidence/issue-4-nas/batch-002-plan.json \
  --permission ../docs/evidence/issue-4-nas/batch-002-permission.json
uv run --directory backend --env-file ../.env python prepare.py
# Prove an unchanged rebuild needs no provider credential:
uv run --no-env-file --directory backend python prepare.py
```

The NAS staging command requires the hash-pinned private PDF/page-text cache; see phase-one.md for cache reproduction. A fresh clone can build directly from the committed reviewed source files with `prepare.py` without reacquiring PDFs. FRUS acquisition replaces its manifest, so run NAS staging with `--merge` after FRUS acquisition, then run the batch-002 merge and the batch-003 HTML merge below to recover all 272 sources.

The acquisition command downloads pinned official XML into ignored `backend/.cache`, checks each volume hash, and extracts only the selections above. Omit `--expanded` to reproduce the historical one-document seed. `acquire_topics.py` fixes the reviewed direct-paragraph ranges and paragraph counts; the positions count only direct TEI `p` children, including document headers before selection, not page wrapping or editorial footnotes. Notes are removed with inline tails retained. `manifest.json` records each source's provenance/use fields and exact input content hash. A changed XML hash or paragraph count requires renewed review.

Preparation rejects unreviewed or unpermitted sources and changed input hashes **before embedding any source**. Cleaned exact duplicates within the same speaker/context are merged with their locators retained. Paragraphs are grouped toward 400–600 **approximate** tokens, using characters/4; paragraph and speaker/context boundaries take precedence. An indivisible long paragraph or short remainder may fall outside that target. This seed yields two passages (459 and 470 approximate tokens), no overlap, retaining sections 1–2 and 3–4. Both are explicitly labeled as mixed reported dialogue rather than single-speaker quotations. Passage IDs hash source identity, normalized text, speaker and context, so metadata/date corrections do not renumber unchanged evidence.

`prepare.py` calls OpenRouter's `/embeddings` in batches of at most 16, initially `openai/text-embedding-3-small`, **1,536 dimensions**, float encoding. Embedding input is the source title, event date (or unknown), speaker, context, then passage text, separated by newlines (`prepare.py`). This is source-context embedding, still exact dense cosine retrieval, without BM25 or fusion. The publication/migration date is omitted from embedding input. A cache key includes this complete input, model and dimensions; each completed batch is saved atomically. Index publication happens only after every vector is available and validated. An interruption preserves completed batches. Unchanged input reuses them without a key. Cache and downloaded XML are ignored and excluded from deployment.

The committed `backend/data/index.json` contains only permitted evidence, metadata and normalized real embeddings, with model/dimension/version metadata. It can be served immediately without the preparation cache or API calls at startup. Exact cosine retrieval normalizes queries and ranks the loaded vectors. Serving embeds only the question, never source documents. Model/dimension configuration mismatches, malformed vectors and missing artifacts fail closed; there is no prompt-only fallback.

## Earlier FRUS-only passage review and index

This section describes the pre-NAS artifact. At the first NAS snapshot, the artifact had 56 passages / 1,996,557 bytes, SHA256 `fdb75a98bb89edd06efacd5e76646699d6e5872d49a2818e2a7cca1223ec7121`. The 15 FRUS passage identities and vectors are unchanged. NAS adds 41 passages (63–604 approximate tokens), all with locators and historical/attribution context. Short complete statements are retained without padding. Both same-page passages and page-crossing selections were manually inspected. See passage-review.json for every NAS boundary and selected-text hash.

The expanded artifact has 15 passages, **172–503 approximate tokens**, **541,165 bytes**, SHA256 `7a6c909f0fbda5eb606c9f6cea034f70a296677d93f0a923339756badf79f47f`. The two original passage texts and identities remain unchanged; 13 were added. All 15 vectors were rebuilt with source context after the initial development failures. An unchanged rebuild reused all 15 embeddings with no provider key.

Every source's passage starts/ends and all selected paragraphs were inspected. Representative boundaries: 293 paragraph 12's question ends one passage and 13 starts with Lee's answer, which repeats the substantive stick/carrot distinction; named speakers and source context remain explicit. 298's gap between 58 and 138 forces a context boundary, preventing an apparent continuous exchange across omitted text. 199's paragraph 7 starts a passage that also contains Carter's replies (8–9); paragraph 10 starts the next passage with explicit attribution to the President. 209's paragraph 4 ends a passage with Lee's dated regional comparison; paragraph 5 starts the normalization exchange with Mondale. Short remainders and mixed dialogue are retained rather than padded with unrelated text. Source contexts warn that these are government records, not certified verbatim transcripts.

The local adversarial development check appends an explicitly synthetic injection to a temporary copy of the artifact. That mutation is never part of `manifest.json`, the committed index, or a historical quotation. The saved development report flags the mutation alongside the original source metadata so it cannot be mistaken for reviewed text.

## Coverage limits

The first NAS batch meets the initial speech/interview count and adds coverage across six topics. Memoir/article material remains absent and documented. The owner accepts the current corpus; further growth is optional and should address observed evidence gaps. Only selected passages from each PDF are included, and family coverage is narrow. Hybrid retrieval, follow-up resolution and the full evaluation remain separate tickets. Diplomatic reporting has a recorder's perspective and can contain contested characterizations. Citations establish provenance and identity, not automatic semantic support. Scores are similarities, not calibrated confidence. Prompt instructions and the small development check do not guarantee resistance to every injection or unsupported attribution.

## Reproduce the reviewed HTML batch

The owner supplied the complete 170-source browser export. Import it into the private cache, then reproduce the 139 reviewed selections; the other 31 remain unadmitted. Original HTML bytes and parsed paragraph hashes are pinned in the ledger/plan. Paragraph numbering refers to nonempty p/li/div blocks from the recorded parser, not visual browser lines.

```bash
uv run --no-env-file --directory backend python import_nas_html.py \
  --input ../nas-html-sources.json --report .cache/nas/browser-html-import.json
uv run --no-env-file --directory backend python stage_nas.py --output corpus --merge \
  --ledger ../docs/evidence/issue-4-nas/batch-003-ledger.json \
  --plan ../docs/evidence/issue-4-nas/batch-003-plan.json \
  --permission ../docs/evidence/issue-4-nas/batch-003-permission.json
```

The raw export and full HTML/text caches remain ignored. A fresh clone can use the committed reviewed excerpts directly without these private files. Source type and event date describe the archived occasion; embedded quotations may have a different speaker or original date, explicitly retained in each passage context.

## Apply the pre-PR context clarification

The two observed development ambiguities and corrected contexts are recorded in [pre-pr.md](../../docs/evidence/issue-4-nas/pre-pr.md). After reproducing earlier batches, apply this existing-source update to recover the current contexts; all archival wording is unchanged. Staging preserves existing manifest order.

```bash
uv run --no-env-file --directory backend python stage_nas.py --output corpus --merge \
  --ledger ../docs/evidence/issue-4-nas/pre-pr-context-ledger.json \
  --plan ../docs/evidence/issue-4-nas/pre-pr-context-plan.json \
  --permission ../docs/evidence/issue-4-nas/pre-pr-context-permission.json
```

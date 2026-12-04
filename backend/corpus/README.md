# Initial historical evidence

The seed is one English U.S. diplomatic record of Lee Kuan Yew's meeting with Dean Rusk on **17 October 1967**, drafted by **Francis J. Galbraith**. It is historical evidence of a recorded conversation, **not a verbatim transcript or a speech authored by Lee**. Both the passage text and context preserve Rusk's replies and the drafter's judgments. Do not turn either into Lee's own statements.

- [Original document 285, FRUS 1964–1968, Volume XXVI](https://history.state.gov/historicaldocuments/frus1964-68v26/d285), printed pp. 634–635, numbered sections 1–4. The document's source note identifies Galbraith and approval on 2 November; that approval date is not the event date.
- [Official volume release](https://history.state.gov/historicaldocuments/frus1964-68v26/pressrelease): **8 August 2001**. This is the publication date, distinct from the 1967 meeting and any website migration date.
- [Pinned official XML](https://raw.githubusercontent.com/HistoryAtState/frus/07d3b195e27c6ccf52bf142383cc46780fb00764/volumes/frus1964-68v26.xml); SHA256 `ee4cb0611d82084fb0609728b9862a3e2e173c99926c4880983ecc607bf19728`.
- [Official repository license](https://github.com/HistoryAtState/frus/blob/07d3b195e27c6ccf52bf142383cc46780fb00764/LICENSE.md): U.S. government public domain plus an explicit worldwide **CC0 1.0** dedication. This supports ingestion, embedding, public passage display, and redistribution of this government-authored record. No endorsement is implied. A local license copy accompanies the source.

Access/review: **4 December 2026**. Source research was bounded to two hours and ended upon verification of the CC0 seed: branch creation at 00:18:48 UTC, official source downloaded at 00:20:25, license retrieved at 00:21:09, first real build at 00:28. These timestamped observations bound the sourcing work in this session well below two hours; they are not a claim to have surveyed all possible sources.

PMO material was excluded: its [terms](https://www.pmo.gov.sg/terms-of-use/) require written permission for reproduction. NAS records also remain outside this seed pending specific reuse clearance. No PMO/NAS restricted text, extracts, or embeddings are committed. Public readability alone was not used as permission.

## Reproduce

From the repository root:

```bash
uv sync --project backend --frozen
uv run --no-env-file --directory backend python acquire_frus.py
uv run --directory backend --env-file ../.env python prepare.py
# Prove an unchanged rebuild needs no provider credential:
uv run --no-env-file --directory backend python prepare.py
```

The acquisition command downloads the pinned official XML into ignored `backend/.cache`, checks its hash, and extracts only document 285's four numbered list items. It excludes editorial footnotes (which discuss other meetings/dates), preserves inline text/tails, and normalizes whitespace. Review compared all four sections against the official rendered document. `manifest.json` records every required provenance/use field, including the hash of `frus-d285.json`, the exact preparation input.

Preparation rejects unreviewed or unpermitted sources and changed input hashes **before embedding any source**. Cleaned exact duplicates within the same speaker/context are merged with their locators retained. Paragraphs are grouped toward 400–600 **approximate** tokens, using characters/4; paragraph and speaker/context boundaries take precedence. An indivisible long paragraph or short remainder may fall outside that target. This seed yields two passages (459 and 470 approximate tokens), no overlap, retaining sections 1–2 and 3–4. Both are explicitly labeled as mixed reported dialogue rather than single-speaker quotations. Passage IDs hash source identity, normalized text, speaker and context, so metadata/date corrections do not renumber unchanged evidence.

`prepare.py` calls OpenRouter's `/embeddings` in batches of at most 16, initially `openai/text-embedding-3-small`, **1,536 dimensions**, float encoding. A cache key includes text, model and dimensions; each completed batch is saved atomically. Index publication happens only after every vector is available and validated. An interruption preserves completed batches. Unchanged input reuses them without a key. Cache and downloaded XML are ignored and excluded from deployment.

The committed `backend/data/index.json` contains only permitted evidence, metadata and normalized real embeddings, with model/dimension/version metadata. It can be served immediately without the preparation cache or API calls at startup. Exact cosine retrieval normalizes queries and ranks the loaded vectors. Serving embeds only the question, never source documents. Model/dimension configuration mismatches, malformed vectors and missing artifacts fail closed; there is no prompt-only fallback.

## Coverage limits

This narrow seed covers the October 1967 discussion of British withdrawal, Vietnam, and U.S. commitments in Asia. It does not meet the parent's eventual broad corpus target, memoir/article coverage, hybrid retrieval, follow-up resolution, or evaluation requirements; those belong to other tickets. Diplomatic reporting has a recorder's perspective and can contain contested characterizations. Citations establish provenance and identity, not automatic semantic support. Scores are similarities, not calibrated confidence.

# Issue #4 expansion review

Reviewed implementation commit `3ed7a06` after committing the work, using two parallel reviewers with fresh contexts as required by `mattpocock-skills:code-review`. The original fixed point is updated main `62ff26a0832655e4eb25e76d14259e927732f8ae`; this continuation review focused on `0399044..3ed7a06` and its integration because earlier first-batch work already has separate review records. The issue and owner-confirmed expansion/permission constraints were supplied to the Spec reviewer. Intentional owner files and `challenge3.md` were excluded.

## Standards

The reviewer found **zero documented-standard violations** and **one nonblocking judgement call**: possible duplicated code in PDF/HTML acquisition metadata, immutable extraction-cache checks and review-status classification. Status precedence differed between formats: PDF checked short text before conflicting dates, while HTML checked dates first.

Addressed by sharing `review_metadata`, `preserve_extraction` and `extraction_status`. Format-specific parsing/header ranges remain explicit. A new artifact-boundary regression failed before the correction and passed afterward: a short document with a conflicting date keeps the date conflict visible for both PDF and HTML. Existing saved acquisition classifications were checked; none changed under the corrected precedence. Cache hash/provenance behavior remains covered by the existing boundary tests.

## Spec

The reviewer found **one actionable P2 issue** under “Preserve speaker attribution, historical context, and event dates separately from site publication/migration dates.” The 19 November 2008 Business China dinner was labelled `parliamentary-speech-text` because its venue was Parliament House. A dinner venue does not establish parliamentary proceedings.

Corrected the ledger, admission decision and manifest to `speech-text`, then rebuilt the index using all 302 cached vectors. An artifact comparison verified that this is the only changed passage field: all 302 texts, contexts, IDs and vectors remain identical. Captures retain their actual preceding `c09a8584…` hash; none was relabelled. The 23-query comparator was rerun against final artifact `99af3daa…`, and the unchanged no-key rebuild reproduced that final hash.

The reviewer identified no scope creep and no additional actionable evidence inconsistency. Sampled answer captures support their manual-review notes. The reviewer explicitly distinguished disclosed remaining work from hidden completion claims: 1,000+ sources, memoir/periodical inclusion, broad held-out evaluation and production resource checks remain incomplete. No new permission blocker was inferred after the owner's confirmation.

Final verification after the fixes: **49 backend tests**, strict mypy **13 files**, unchanged current artifact rebuild with **zero new embeddings**. Desktop/mobile smoke checks each passed **5/5** and the HTML exporter **2/2** on the immediately preceding metadata snapshot; the fix does not change frontend code, passage text or rendering behavior. Paid generation was not rerun solely for the genre correction, and no final-hash real-model run is claimed.

Standards: 0 hard violations, 1 possible duplication smell addressed. Spec: 1 actionable genre error corrected; disclosed expansion/evaluation obligations remain open.

Both reviewers subsequently inspected fix commit `455ffa6`. Standards confirmed the duplication finding is addressed and found no new actionable issue. Spec independently compared the two artifacts, confirmed the single genre-field change and unchanged 302 texts/contexts/IDs/vectors, checked the final comparison hash and found no remaining actionable finding. Final follow-up: **Standards 0 remaining; Spec 0 remaining**, with the disclosed expansion and verification obligations still open.

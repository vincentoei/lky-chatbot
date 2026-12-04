# Post-commit two-axis review

The first review below is historical. Its two verification findings are superseded by the continuation review at the end of this file.

Fixed point: `main`, `423aefa5daabff5d24a84d8da8fa012e521ea35d`. Reviewed implementation/evidence head: `7f34e10`; commits `c98ff04` and `7f34e10`. Separate read-only agents reviewed Standards and Spec in parallel, as required by the implement/code-review skills. No paid calls or external mutations were part of review. Existing unrelated untracked files were excluded from the proposed changes.

## Standards

No actionable Standards findings.

- No documented-rule breaches found. Both commits follow Conventional Commits; `challenge3.md` is absent from the proposed changes; domain terminology and the offline-built corpus architecture remain consistent with the glossary and ADR.
- No baseline code smells warrant changes in these small, direct hunks.
- Existing unrelated untracked files remain outside the proposed changes.

Reviewed the diff against `423aefa5daabff5d24a84d8da8fa012e521ea35d`, changed documentation/evidence, commit subjects and untracked-file inventory.

## Spec

No new actionable implementation defects or scope creep found in the reviewed changes. Two acceptance requirements remain partially verified; their disclosure is accurate but does not satisfy them.

- **Deployed cold-start verification remains outstanding.** Spec: “Verify cold-start behavior, artifact loading, memory/bundle feasibility, streaming, evidence links/display, and a recoverable failure on the deployed app.” `cold-chat.json` records `verified_cold: false`; its correlated invocation was hot with cold duration −1. Successful warm operation, 261 MB peak memory and local fresh-process startup support feasibility, but do not establish cold operation with the final deployed artifacts. Retain this as an unmet acceptance item until platform-confirmed cold evidence is captured.
- **Original NAS source-link access remains unverified.** Spec: “A signed-out reviewer can … try the evaluated chatbot with usable source references.” The parent additionally requires “working source links from verified metadata.” `deployed-browser.json` records HTTP 202 from a direct probe and CloudFront 403 in the signed-out browser. Working in-app passages, public committed selections and a verified FRUS link provide useful references, but do not establish usable original NAS links. The submission accurately limits its claim.

The other issue #9 criteria have corresponding evidence: selected configuration/index identity, deterministic request and failure checks, active platform firewall with live 429/recovery, accounting observations, signed-out desktop/mobile use, reproducibility documentation, verified examples and tracked/history audit.

The owner’s explicit waiver removes the original financial thresholds and key-limit reduction as delivery gates. The documentation preserves remaining controls and avoids claiming those waived criteria were satisfied. No parent specification change, unrelated feature work, or newly incorrect serving behavior was identified.

## Disposition

No implementation fixes were required. Keep issue #9 open with the cold-start and original NAS-link verification items explicitly unmet; neither is relabelled as passed. The owner can review/use the deployed application and all evidence while those external verification limits remain disclosed.

Standards: 0 findings, no worst issue. Spec: 2 partial-verification findings, with deployed cold-start evidence the largest outstanding item within that axis.

## Continuation Standards review

Fixed point remains `423aefa5daabff5d24a84d8da8fa012e521ea35d`; reviewed implementation `c1d2de7` and final evidence/docs `2f27e10`. A separate read-only Standards agent found **0 actionable findings; no worst issue**.

All commits follow Conventional Commits and excluded local files remain excluded. No baseline code smells warrant changes. The reviewer independently verified that all 267 unique fallback IDs exactly match reviewed NAS sources permitting display and redistribution at pinned `c98ff04`; every linked file exists, matches its manifest SHA256 and is byte-identical to the current corpus. The frontend preserves the original URL and labels reviewed selections distinctly. Final docs match the correlated cold invocations and retain the old warm capture and redundant HTTP probe's 429.

## Continuation Spec review and disposition

A separate read-only Spec agent reviewed `2f27e10` against the same fixed point and current issue #9 plus the owner's authorized fallback revision: **0 remaining actionable findings or scope creep; no worst issue**.

Exact production request/deployment correlation establishes cold initialization with the frozen index (839 ms health; 843 ms actual completed NAS chat). Earlier warm streaming evidence remains unchanged. Usable NAS references are satisfied through the permitted fallback: the actual evidence-panel link opens the pinned reviewed selection and independent signed-out browser navigation returned 200. Original NAS 403 and redundant HTTP-client 429 remain disclosed. The reviewer independently verified all 267 permitted fallback IDs and file provenance. Models, backend configuration, corpus and retained operational controls are unchanged.

The two earlier partial-verification findings are resolved by the new evidence and authorized fallback, without claiming original NAS availability is repaired. Proceed to PR review for issue #9. Parent issue #1 remains untouched and open.

Final totals: Standards 0; Spec 0.

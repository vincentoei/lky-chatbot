# Issue #9 acceptance evidence

Ticket: [Deliver a bounded-cost reviewer demo and reproducible submission](https://github.com/vincentoei/lky-chatbot/issues/9). Started from updated `main` at `423aefa5daabff5d24a84d8da8fa012e521ea35d`, branch `feat/issue-9-reviewer-demo`. Only issue #9 is in scope. The parent issue is not modified or closed.

The owner revised issue #9 during implementation to waive the original $10 project ceiling/$4 reviewer reserve and lowering the current provider cap as delivery gates. Rate limiting, credentials, bounded requests, usage reporting and disable controls remain. Financial observations are reported without claiming the waived criteria were met.

## Acceptance matrix

| Ticket criterion | Evidence / current verification |
| --- | --- |
| Deploy selected configuration and permitted corpus; cold start, loading, memory/bundle, streaming, evidence and recoverable failure | Local byte-identical cache rebuild loads the frozen 10,620,786-byte index with 272 sources / 302 passages. Selected configuration is dense / GPT-5.4 / source-specific-v2. Final deployed smoke and invocation metadata pending at this capture stage. |
| Server-side credentials; bounded input/history/context/output/retries; usage and disable switch | 116 backend tests pass, including disabled/missing credentials, body/question/history limits, retrieval context, output bounds, bounded retries and incomplete streams. Secrets stay in server environment variables. [Usage reporter](../../../scripts/report_usage.py) makes metadata-only calls. Live deployment checks pending. |
| Shared/platform rate limit; provider controls and usable feedback | Active valid Vercel frontend rule: 6 POSTs/IP/minute/region, shared across instances. [Reproducible config](../../deployment/web-firewall.json); supported IP key after path-key rejection as Enterprise-only. Signed-out local 429 → guidance/Retry-After 60 → successful next request passes. Live platform enforcement pending. Existing provider $10 lifetime cap/no reset retained; owner waived reducing it. |
| Observed spend and accurate operational limits (owner-revised) | [Before snapshot](budget-before.json): current key $3.81240659; conservative prior usage $1.97 counted once; project $5.78240659. Original allowance remaining $4.21759341 is an observation, not a reserved account partition. Final observation pending. Historical category gap and cost-gate waiver disclosed. |
| Signed-out repository/demo, mobile readability and fresh-session real question | Local public desktop suite 21 passed / 1 gated-only skip. Mobile and live signed-out checks pending. |
| Setup, environment names, corpus notes, reproducible indexing/evaluation, architecture, actual results and limitations | [README](../../../README.md), [submission/technical notes](../../submission.md), [operations](../../deployment/operations.md), [corpus notes](../../../backend/corpus/README.md), and [local checks](local-checks.json). Actual cached rebuild and offline development/fresh-held-out replays succeed without provider calls. |
| Verified permitted direct evidence, extrapolation and follow-up examples; describe RAG, not fine-tuning | [Examples](examples.md) use d09/d14 dense captures and the current d19 dense retest. [Verification](example-verification.json) matches cited text/IDs to the committed index and checks all three use flags. The issue #8 human endorsement covers the corresponding reviews. No fine-tuning is claimed. |
| No credentials/env/assessment/restricted text or index in tracked content/history | [Public audit](public-audit.json) scans all locally reachable history and current tracked files, known local secrets and common credential patterns; no findings. Six index and six manifest revisions have reviewed, permitted-use metadata. NAS rights rely on owner attestation; written terms not independently inspected. Remote unreachable objects/unknown secret formats are not certified. Final new-commit scan pending. |
| Final frontend checks, focused backend checks, deployed smoke; no parent change/closure | Backend 116 passed; strict mypy 20 modules; frontend type/build passed; public desktop 21 passed / 1 skip. Mobile, final deployed smoke and post-commit two-axis review pending. Parent left untouched. |

## Scope of evidence

Deterministic tests use clearly synthetic provider responses and real application/retrieval orchestration; they do not establish model quality or live shared-rate enforcement. Source/answer review remains the human-endorsed issue #8 record. No prompt, resolver, retrieval or corpus changes were made to tune held-out questions. The static API root now points to `/health` for actual configuration instead of falsely labelling serving as prompt-only.

Existing untracked planning/glossary/ADR/catalogue files and the local assessment are preserved and excluded from commits and clean deployment snapshots. No secret values appear in this record.

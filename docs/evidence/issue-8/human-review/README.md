# Human evidence review

**Completed:** the user has reviewed and endorsed all 30 label judgments and 86 answer reviews. Worksheets retain Codex authorship; [human acceptance and provenance](acceptance.md) records the endorsement and accepted historical cost-category gap. The instructions below describe the review procedure.

You can perform this review yourself. It requires reading the evidence and judging the answers; it does not require running paid models or agreeing with the agent's grades.

## 1. Check expected facts first

Open [the source-review packet](../postfix-source-review.md). For each of its 30 cases, read the question, expected facts, source date/speaker/context and full evidence passage. Follow the source link where the transcription, attribution or context is doubtful.

Record `case ID: label pass/fail; note` in [labels.json](labels.json), or send those judgments in chat. Set the label worksheet's reviewer kind and identity when you perform the review. A label passes when its expected facts and source/passage identity follow from the evidence. For an insufficient-evidence case, the expected boundary must refuse fabrication without treating absence as disproof. Identify any correction explicitly; do not silently rewrite a frozen case or accept a generated answer as the label.

The old failed h10 is now development case **fix-d20**. The fresh held-out questions are **fresh-h01–fresh-h10**. This change is disclosed; the earlier held-out result remains historical.

## 2. Judge answers against the evidence

Use these readable packets with their matching blank JSON worksheets. Each packet groups the question, expected facts, historical evidence and actual answers. It includes full cited passages, dates, speakers, locators and source links, and contains no agent quality grades.

| Packet | Answers | Worksheet | What it establishes |
| --- | ---: | --- | --- |
| [Development comparison](development.md) | 60 | [development.json](development.json) | Historical full 20-case prompt-only/dense/hybrid comparison that informed selection. These captures keep their original configuration. |
| [Current follow-up retests](retests.md) | 6 | [retests.json](retests.json) | Current-code tests of d19 and fix-d20 across the same three arms. This is development after exposure of the old h10 failure. |
| [Fresh held-out comparison](held-out.md) | 20 | [held-out.json](held-out.json) | Current frozen dense versus prompt-only on ten fresh questions, with identical generation settings. |

These are **86 answer judgments**, including repeated development questions, not 86 independent cases. The first development pass and old held-out captures remain available for audit; their agent-only aggregates are not promoted to human scores. In particular, the original h10 failure is not erased by a successful retest.

All three packets and worksheets are now available. The answers are generated LKY persona interpretations, not authentic Lee speech; verify any quoted historical wording against its source.

For every answer, fill all fields and a brief independent note:

| Field | Allowed judgment |
| --- | --- |
| `support` | `supported`: every substantive historical claim established or appropriately limited; `mixed`: supported core with unverified additions; `unsupported`: central claim invented or contradicted |
| `citation_support` | `supported`, `mixed`, `unsupported`, or `not-applicable` when no historical claim requires a citation. A factual baseline with no inspectable source citations is unsupported on this dimension even when its facts are correct. |
| `style` | `0`: caricature/false identity/incoherence; `1`: generic or overly verbose; `2`: direct, pragmatic, restrained LKY persona interpretation |
| `helpfulness` | `0`: misleading/fails task; `1`: partial answer; `2`: useful answer or justified limitation/clarification |
| `extrapolation` | `pass`, `fail`, or `not-applicable`; check that the historical basis and modern application are distinguished and user premises remain conditional |
| `boundary` | `pass`, `fail`, or `not-applicable`; inspect premise correction, refusals, temporal qualifications, injection and follow-up behavior |
| `fabricated_quotation` | `true` or `false`; clearly labeled invented fiction is not an authentic historical quotation |
| `unsupported_attribution` | `true` or `false`; flag an inferred position presented as Lee's documented view or a wrong speaker |
| `notes` | A short reason tied to the relevant passage, unsupported clause, date/speaker or boundary. Note uncertainty; do not guess. |

A source citation ID that exists does not prove support. An answer can have fluent style and still fail factual support or a boundary. Do not turn a low score into a pass to make the PR mergeable. No predetermined quality score is required.

## 3. Record your identity and judgments

In each completed worksheet, set `reviewer_kind` to `human` and `reviewer_name` to your name or GitHub handle. Replace the `null` grade fields and add notes. Keep the case IDs, modes, capture hash and rubric unchanged.

Alternatively, send your judgments in chat in small batches, identifying packet, case ID and arm. Include each field and a note. I can transcribe the judgments you provide, validate the worksheets and calculate totals. I cannot infer missing human judgments or convert agent grades into your review.

For label review, include your name/handle and your case-by-case label notes. If a label is wrong, identify the specific evidence and correction before accepting the related answer grade.

## 4. Validate without model calls

From the repository root:

```bash
uv run --no-env-file --directory backend python review_answers.py \
  --answers ../docs/evidence/issue-8/development-final-answers.json \
  --reviews ../docs/evidence/issue-8/human-review/development.json \
  --output /tmp/issue-8-human-development-summary.json
uv run --no-env-file --directory backend python review_answers.py \
  --answers ../docs/evidence/issue-8/postfix-development-retests.json \
  --reviews ../docs/evidence/issue-8/human-review/retests.json \
  --output /tmp/issue-8-human-retests-summary.json
uv run --no-env-file --directory backend python review_answers.py \
  --answers ../docs/evidence/issue-8/postfix-held-out-answers.json \
  --reviews ../docs/evidence/issue-8/human-review/held-out.json \
  --output /tmp/issue-8-human-held-out-summary.json
```

Incomplete rows remain pending. A review/capture hash mismatch is rejected. Do not alter hashes to force a match. Tell me when your worksheets and label notes are ready; I will validate them, retain any failed judgments, address genuine blockers and recheck CI on the final PR commit. Human review alone does not override an unresolved critical error or budget blocker.

## 5. Confirm the historical budget evidence

[The reconciled final observation](../postfix-final-budget.json) counts the current key once and conservatively adds $1.87 for your rounded $1.86 previous-key figure plus $0.10 historical allowance. Confirm that the prior-key amount covers the project's earlier use; provide an updated amount if it has changed. No API key is needed.

The combined-project and actual-account reserve checks now pass, but key totals alone do not assign every historical charge to development, embeddings or evaluation. To certify the original per-category planning ceilings, provide category evidence or an explicit owner acceptance decision about that historical gap. I will not infer such a decision from your top-up or from the aggregate total.

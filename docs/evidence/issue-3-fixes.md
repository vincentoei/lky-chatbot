# Issue #3: PR review fixes

PR #11 remains open and unmerged. This record supersedes the original broad answer-support verdict in [issue-3.md](issue-3.md). Verified runtime code: `43b381f688f501cfad17eaa1a4ba76560ec895c4`; subsequent evidence-only commits do not change that runtime.

## Answer support

The captured [failure](issue-3-temporal-before.json) turned the account's conditional expectation of holding until April 1971 into completed withdrawal by April 1971. Retrieval and citation mapping were correct; generation was not sufficiently faithful.

| Configuration | Observed result |
| --- | --- |
| GPT-4.1 Mini, stronger temporal instructions, temperature 0.5 | [Prompt-only answers](issue-3-temporal-prompt-only.json) and [browser answers](issue-3-temporal-prompt-only-browser.json) still added the unsupported completion date. |
| GPT-4.1 Mini, same prompt, temperature 0 | [Both original-question repetitions](issue-3-temporal-mini-zero.json) repeated the error. Lower variability did not fix it. |
| GPT-4.1, temperature 0 | [Local comparison](issue-3-temporal-gpt41-local.json) removed the literal completion-by error, but review found an invented process start/order. [Expanded deployed checks](issue-3-temporal-gpt41-deployed.json) still inferred sequencing despite stronger instructions. This configuration was rejected. |
| GPT-5.4, low reasoning, no temperature, 1,024 combined reasoning/output tokens | [Eight local answers](issue-3-temporal-gpt54-local.json) and [eight new deployed answers](issue-3-temporal-after.json) passed independent source comparison for the targeted timing conditions. All finish with `stop`, cite section 1, and use the correct index. |

The final prompt explicitly preserves temporal relations and conditions, distinguishes expectations from accomplished events, leaves unstated stages/dates unestablished, and attributes quoted wording to the reported account. The stronger generator was selected on observed failures, with no source/index changes. Reasoning content is excluded and is never rendered or stored in these answer reports. The API still streams actual provider answer content; it does not simulate streaming from a prewritten answer.

Four development questions are each run twice: original withdrawal concern, completion-deadline premise, pound condition/expectation, and unstated process start/inevitability. Independent review found no material unsupported temporal statement in the final eight deployed answers, including their expanded conclusions. This is a targeted development regression, **not a held-out evaluation, broad accuracy estimate, or guarantee about future answers**.

The warning heuristic initially missed a `withdrew` variant and incorrectly treated unrelated “no longer” as negation of the date. The command now flags the observed affirmative sequence narrowly. Semantic review remains a separate, mandatory step; passing automated checks is not the support verdict. Truncated completions are rejected by the live regression command. See [reproduction instructions](../../README.md).

## Automatic PR previews

The PR-linked frontend previously returned 503 (missing demo configuration), and its API rejected chat access. [Sanitized variable metadata](issue-3-preview-configuration.json) records the fix: sensitive variables scoped only to `feat/issue-3-dense-evidence`, a separate preview API token shared by the two servers, the stable API branch URL, and server-only API protection authentication. Both are now automatic GitHub deployments of the verified runtime commit:

- Frontend: `dpl_Ab3qwtvJ9omA2BXzjdC3XVQh7aKB`, https://lky-chatbot-p237fscmi-vincent-oeis-projects.vercel.app.
- API: `dpl_C2KX4q9RuGcVgmqgN7p14DCXLPob`, https://lky-chatbot-5439yjxl0-vincent-oeis-projects.vercel.app.

[Access probes](issue-3-fix-access.json): authenticated frontend **200**, anonymous frontend **401** with Basic challenge, unauthenticated API **401**, API health **200** with GPT-5.4 and the actual initial artifact. Vercel protection stays enabled. The supplied OpenRouter key is stored only as a branch-scoped sensitive API variable; no key value is in source/evidence.

Fresh [desktop/mobile browser results](issue-3-fix-browser/results.json), [desktop capture](issue-3-fix-browser/desktop.png), and [mobile capture](issue-3-fix-browser/mobile.png) verify real answers, keyboard citation activation and disclosure focus, event/publication dates, locators, readable original-source navigation, no horizontal overflow, normal completion, and refresh reset. Both answers were compared with section 1. A browser-harness selector was adjusted to choose the first of repeated valid `[E1]` references; this was not a product failure.

The temporary frontend browser-test credential has been revoked. Branch-scoped application secrets and the server credential needed to reach the protected API remain configured so future pushes stay usable. Production variables and traffic were not changed.

## Cold startup and checks

[Final cold record](issue-3-fix-cold.json): exact API request `2wvzg-1796350713234-2d3e5c7509cd`, platform-confirmed **cold**, **989 ms** initialization, **195 MB** peak memory, first delta **4.977 s**, successful completion **8.310 s** through the automatic frontend. The actual chat header matches index SHA256 `ff4ec906b580f52266ba9c5dc43a8e6bcf9e7223978745f842f19d3101b9c269`. The two-passage 72,275-byte artifact and dependency bundle are unchanged from the original 8.02 MB bundle inspection; no corpus expansion occurred.

All **17 backend tests** and strict Python typing for all six checked modules/scripts pass. The API default/request-contract test failed before the generator change and passes afterward, including model, token cap, reasoning exclusion and absent temperature. Normal CI uses provider stubs and makes no paid calls. [CI for runtime commit 43b381f](https://github.com/vincentoei/lky-chatbot/actions/runs/47250326527) passes, including frontend type/build and desktop/mobile smoke checks; both Vercel deployments and the preview-comment check also pass.

## Cost and remaining limits

Verified OpenRouter catalog rates for GPT-5.4 were **$2.50/M input tokens** and **$15/M output tokens** on 2026-12-04; reasoning counts as output. The request cap is 1,024 combined tokens, fallback routing is disabled, and pre-output retry remains bounded to one. [Observed key usage](issue-3-fix-budget.json) increased from **$0.69412445** to **$0.91347761** during this window (**$0.21935316**), including failed experiments and a browser-harness retry. The supplied key has a $10 non-resetting cap and $9.08652239 remaining at the snapshot; these observations do not ring-fence account funds from other use.

Existing production `OPENROUTER_MODEL` overrides still select the old baseline generator. When a release is authorized, set that production override to `openai/gpt-5.4` before deploying this branch. No production release or merge was performed. The controlled preview is ready for owner review with Vercel access and the existing demo password; it is not an anonymous public release.

## Standards

Independent review of `e75a533...43b381f`: **0 documented-standard violations; 0 actionable heuristic findings**.

## Spec

The intermediate GPT-4.1 sequencing finding was retained and addressed rather than relabeled as a pass. Independent source review of the final deployed report: **all eight captured answers pass the targeted support check**, with no remaining material temporal overstatement. The verdict applies to these captured cases only. No broader quality claim is made.

No human check needed. Reviewers had the source, runtime access, actual browser evidence and platform cold metadata. The PR is deliberately left unmerged.

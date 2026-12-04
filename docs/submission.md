# Implementation and technical notes

[Try the reviewer demo](https://lky-chatbot-web.vercel.app) · [Public source branch](https://github.com/vincentoei/lky-chatbot/tree/feat/issue-9-reviewer-demo) · [Release evidence](evidence/issue-9/acceptance.md)

This is retrieval-augmented generation (RAG) and prompting. No model was fine-tuned. The LKY persona is an interpretation, not Lee Kuan Yew himself. Historical evidence supports recorded claims; applying it to a modern situation is explicitly labelled extrapolation.

## Architecture and tradeoffs

```mermaid
flowchart LR
  B[Browser: current chat in memory] --> W[Vercel: Next.js frontend]
  F[Vercel Firewall: per IP rate limit] --> W
  W -->|Server-only bearer token| A[Vercel: FastAPI]
  A --> I[Offline-built index in memory]
  A --> O[OpenRouter: query embedding, optional resolver, generation]
  C[Reviewed permitted source selections] --> P[Offline Python preparation]
  P --> I
```

The browser streams newline-delimited JSON through a same-origin Next.js server route. FastAPI bounds the question/history, optionally resolves a referential follow-up, retrieves evidence, then streams generation. Source IDs, dates, locators and URLs come from the server's selected passages. Unknown markers remain unlinked. Evidence and recent answers are untrusted context. An explicit completion event is required; interrupted output remains incomplete and can be retried.

An offline-built, read-only index keeps source downloads, parsing and document embeddings out of requests. Exact cosine search is feasible for 302 passages and avoids a managed vector database. BM25 is built once from the same passage text; hybrid uses equal-weight reciprocal rank fusion with constant 60. Configuration remains selectable for evaluation. Corpus updates require rebuilding and redeploying. The two-project setup adds deployment/token coordination; the actual cold-start and memory evidence is linked in the release record.

## Actual selected configuration

| Setting | Selected value |
| --- | --- |
| Retrieval | Dense, exact normalized cosine |
| Query embedding | `openai/text-embedding-3-small`, 1,536 dimensions |
| Generator | `openai/gpt-5.4`, low reasoning, excluded from display |
| Follow-up resolver | `openai/gpt-4.1-mini`, at most one call, no retries |
| Candidates / context | 20 candidates; up to 5 passages; approximately 4,000 evidence tokens |
| Output | 1,024 provider reasoning/output tokens; 8,000 received characters |
| Prompt | `source-specific-v2` |
| Corpus SHA256 | `3a5f53e5c0db0859369cdbfd084f94a740371b5e370c7d4ac812e41675dc4347` |

The [freeze](evidence/issue-8/postfix-frozen-configuration.json) pins the serving code, corpus, prompts and selection rationale. Dense was chosen from development results, before fresh held-out generation. Hybrid was implemented and compared, with no assumed advantage.

## Corpus access and permission

The committed artifact contains 272 sources / 302 passages: 267 NAS records (1959–2011) and five CC0 FRUS diplomatic records (1967–1978). Selections include speeches, interviews and explicitly labelled other historical material; they are not full transcripts. There are no memoir excerpts or authored periodical articles. Family/resilience coverage is narrower than governance/economics/geopolitics.

FRUS has a recorded CC0/public-domain basis. NAS processing, provider use, display and redistribution rely on the owner's reported permission, including additional sources. Written NAS terms were not independently inspected. Source records preserve attribution and this permission basis; readable archive pages alone are not a redistribution licence. Excluded publisher/PMO materials and private download caches are not shipped. [Detailed access/use notes and acquisition commands](../backend/corpus/README.md) retain the review and acquisition provenance.

For normal setup, serve the committed index without rebuilding or paid document embeddings. To rebuild from the committed reviewed source selections:

```bash
uv sync --project backend --frozen
uv run --directory backend --env-file ../.env python prepare.py \
  --manifest corpus/manifest.json --output /tmp/rebuilt-index.json \
  --cache .cache/embeddings.json
```

A private compatible cache reuses completed embeddings; a fresh cache needs a provider key and paid embeddings. Preparation verifies source-use flags, review state and content hashes before calls. Acquisition can depend on private owner exports and original archive availability; the committed reviewed selections make index reconstruction possible without those raw exports. Never describe a fresh paid rebuild as free or byte-identical across changing providers.

## Evaluation and reproduction

The history contains 166 answer captures on 40 unique questions, including repeated development runs. The accepted current protocol has 20 development and 10 fresh held-out cases. The source-context correction moved exposed old h10 into development and used ten fresh questions for confirmation. Historical development plus six current retests is explicitly distinguished from a full new development run.

Fresh known-passage retrieval has five eligible source-specific questions. BM25, dense and hybrid each hit 5/5 at five, MRR 1.000. Local warm medians were 0.52 / 11.06 / 11.68 ms respectively, excluding query-embedding network latency. This is a small diagnostic set, not exhaustive recall or general accuracy.

Human-endorsed agent judgments on ten fresh held-out dense answers mark historical support 10 supported / 0 mixed / 0 unsupported; citation support is 9 supported / 1 not applicable. Prompt-only has 1 supported / 6 mixed / 3 unsupported. Dense fresh-h10 fails the required date-context boundary because the prose omits May 1977 despite correct retrieval/source metadata. Prompt-only fresh-h08 contains a fabricated family-rule quotation and unsupported attribution. These failures remain disclosed. Style is assessed separately from factual/citation support. [Human endorsement](evidence/issue-8/human-review/acceptance.md) preserves worksheet authorship and hashes; provisional wording inside old machine summaries records the earlier stage.

Offline replay needs no provider key:

```bash
uv run --no-env-file --directory backend python evaluate_answers.py \
  --cases ../docs/evidence/issue-8/postfix-cases.json retrieval --split development \
  --query-vectors ../docs/evidence/issue-8/development-vectors.json \
  --output /tmp/development-retrieval.json
uv run --no-env-file --directory backend python evaluate_answers.py \
  --cases ../docs/evidence/issue-8/postfix-cases.json retrieval --split held-out \
  --freeze ../docs/evidence/issue-8/postfix-frozen-configuration.json \
  --query-vectors ../docs/evidence/issue-8/postfix-held-out-vectors.json \
  --output /tmp/held-out-retrieval.json
```

[Evaluation reproduction](evidence/issue-8/postfix.md#reproduction) includes paid capture commands, the existing ledger and the frozen code revision if future code fingerprints differ. Paid evaluation retains its historical budget guards even though the owner waived issue #9's financial delivery gates. Do not reset the ledger. Model answers are nondeterministic; saved captures record actual outputs. [Verified permitted examples](evidence/issue-9/examples.md) cover direct evidence, modern extrapolation and a current-chat follow-up.

## Limitations and operations

NAS metadata and its officially linked document remain blocked by CloudFront in signed-out browsers here (403), although HTTP probes now return 200. Each permitted NAS evidence panel now offers a labelled reviewed excerpt pinned to the public corpus commit, preserving the original link. This fallback was opened from a real answer and verified HTTP 200 in a signed-out browser; it is a selection, not a full archive document. Citations establish provenance, not automatic semantic support. The corpus is selective; absent evidence does not disprove a historical view. Diplomatic records preserve a recorder's perspective. The system performs no live search and cannot verify contemporary premises. The English follow-up heuristic can miss implicit references; model rewrites and date preservation do not guarantee correct conversational meaning. Prompt injection and unsupported attribution remain model risks despite boundaries and reviewed examples.

[Setup and environment names](../README.md#local-setup) contain no secret values. [Operational controls](deployment/operations.md) describe public access, rate-limit scope, provider caps, usage reporting, disable/recovery and deployment reproduction. Browser history is held in memory only and refresh clears it. No production chat-content diagnostics are installed; questions still go to OpenRouter/providers under their policies.

Production cold initialization is verified against the actual frozen index: 839 ms for a correlated health request and 843 ms for the final real NAS chat, with peak memory 258/257 MB of 2,048 MB. See [continuation evidence](evidence/issue-9/acceptance.md#continuation-verification). The old warm chunk capture remains labelled warm. Frontend commit `c1d2de7` adds evidence links; evaluated backend fingerprints, models, retrieval and corpus remain unchanged.

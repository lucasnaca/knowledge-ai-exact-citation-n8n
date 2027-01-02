# Knowledge.AI — Exact Citation for n8n (R29)

An importable **31-node workflow** for verifying literal quotations in supplied RAG source records before editorial review. It calls the [Exact Citation Actor on Apify](https://apify.com/knowledge.ai/knowledge-exact-citation), independently checks the returned audit contract, groups corrections by source and records minimal decision metadata in an n8n Data Table.

[Download the workflow JSON](workflows/exact-citation-r29.json) · [PASS input](examples/pass.json) · [FAIL input](examples/fail.json)

## Developer quickstart

[Try the interactive Citation Lab](https://knowledge-ai-citation-lab.flashybrook512.chatgpt.site) — test three fictional quotation-attribution scenarios in your browser with no account or API credits. This simplified demo is not the production Actor.

[Read the RAG quotation verification tutorial](guides/rag-quotation-verification.md) or use the [Python API example](examples/direct_api.py) directly, with no dependencies outside the standard library. The example supports a local dry-run without using credits.

## Why use it?

A generated report can contain a real quotation but attribute it to the wrong document. Exact Citation checks the quotation against its declared record and can identify alternative exact-match source candidates. It does not use another LLM. This is literal quotation verification, **not** factual verification, semantic entailment, source credibility or permission to publish.

## Choose the audit that matches your RAG failure

Quotation accuracy and evidence retention are different checks. A quotation can match its source while a pipeline update silently drops mandatory evidence; conversely, retained evidence does not prove the quotation was correctly attributed.

| What you need to check | Recommended starting point | What the check cannot establish |
|---|---|---|
| A generated quotation has the wrong source, or is absent from the supplied source text | [Exact Citation](https://apify.com/knowledge.ai/knowledge-exact-citation) | Factual truth, semantic entailment, or source credibility |
| A RAG pipeline change loses evidence relative to a source-revision anchor or a prior capture | [Evidence Transit](https://apify.com/knowledge.ai/knowledge-evidence-transit) | That the resulting answer is factually correct |
| What is the cheapest fixed set of questions that separates different declared decision outcomes? | [Decision Questions](https://apify.com/knowledge.ai/knowledge-decision-questions) | Prediction of the actual outcome or answers to unknown questions |
| Which declared failure domains could break the minimum evidence coverage? | [Evidence Resilience](https://apify.com/knowledge.ai/knowledge-evidence-resilience) | Independent verification of source authenticity or probabilities of failure |
| What is the least-cost evidence set satisfying declared coverage requirements and failure scenarios? | [Evidence Budget](https://apify.com/knowledge.ai/knowledge-evidence-budget) | Actual collection prices or correctness of caller-declared coverage |

### Five complementary tools for RAG release review

[Read the five-tool RAG release audit guide](guides/five-tool-rag-release-audit.md).

Start with the two deterministic checks below. Then use Decision Questions, Evidence Resilience and Evidence Budget to explore decision uncertainty, correlated evidence failures and coverage costs using your own declared scenarios. Explore the [Knowledge.AI portfolio on Apify](https://apify.com/knowledge.ai); pricing and usage limits are set by each Actor. Private synthetic QA exercised all five tools with expected results; this is not an external benchmark or a guarantee of factual correctness.

### A practical two-stage QA pattern

For a fictional RAG release, freeze a known baseline and its required evidence anchors, then compare the candidate capture with Evidence Transit. If required evidence is missing, correct the pipeline before editorial handoff. Separately, use Exact Citation to check any quotations in the candidate report against the supplied source records. A literal quotation pass must not override a failed evidence check, and neither audit grants approval to publish.

This repository implements the quotation-checking stage only; the two-stage pattern is a proposed integration, not an executed combined workflow. Start with the credential-free preview below to understand its decision contract. Use [the Knowledge.AI Store profile](https://apify.com/knowledge.ai) to explore the other published tools and confirm current pricing before running them.

## Try the preview before connecting any accounts

1. Download `workflows/exact-citation-r29.json` and import it into an n8n instance supporting the native Data Table node (and the node versions in the included export).
2. Keep the workflow inactive. Manually run **Run credential-free demo**. The default synthetic sample is FAIL; change the constant `DEMO` to `PASS` in **Choose synthetic quotation sample** to test the other branch.
3. Inspect **Inspect demo decision and corrections**. The offline demo replays engine-generated fixtures, makes no paid Actor call and never writes to the ledger. Preview is always blocked from release, even when quotations pass.

## Connect the live workflow

1. Configure **Header Auth** on **Receive authenticated report** with a unique secret you generate. Do not expose it in workflow JSON.
2. Create an Apify API token restricted to this Actor and configure it as an n8n HTTP Bearer Auth credential on **Run Exact Citation**. The exported workflow pins Actor build 0.10.1, restricts permissions, uses a USD 0.05 maximum-charge request parameter, and has no automatic paid-request retries. Check current Actor pricing and your Apify account limits before running. A capped, interrupted or timed-out run must not be treated as success.
3. Create a private native n8n Data Table with the following columns, and select it in **Insert audit in native Data Table** (replace the placeholder ID).

| Type | Columns |
|---|---|
| String | audit_id, report_id, decision, actor_gate, review_rows, reason |
| Number | revision, citations, verified, needs_correction |
| DateTime | received_at |

4. Send an authenticated POST to the webhook URL displayed in your n8n instance, using [examples/pass.json](examples/pass.json) and [examples/fail.json](examples/fail.json). Set Content-Type to application/json and the header you configured in step 1. Test the webhook before activating it; use only fictional or authorized source material. Verify the audit entry and decision for both cases. Test unavailable Actor and ledger failure before production.

## What to expect

| Example | Literal citation verdict | Live editorial decision |
|---|---|---|
| PASS | Quotation matches the declared record | READY_FOR_EDITORIAL_REVIEW |
| FAIL | Quotation occurs in a different supplied record | HOLD_FOR_CORRECTION |

Invalid input receives HTTP 400; an unavailable/inconsistent Actor report or uncertain ledger write holds the request. A passing citation is only a handoff for human editorial review. Never automatically accept alternative source candidates, retry uncertain charges or publish a report based solely on this gate.

The live template accepts up to 500 supplied records and 300 citations subject to its total payload bound. Inputs use opaque report IDs and explicit revision numbers. The exported workflow does not save successful or failed execution data, and the Data Table receives only audit metadata, not quotation or source text. Review your own n8n and Apify retention, privacy and billing settings before using real content.

## Consume the webhook response safely

The HTTP status alone is not the editorial gate. In particular, both completed PASS and completed FAIL can return HTTP 200. For the live workflow, inspect the JSON fields as well as the HTTP status.

| HTTP status | `decision` | Consumer action |
|---|---|---|
| 400 | `INVALID_REQUEST` | Stop; correct the input issues. No Actor call or ledger insert on this branch. |
| 200 | `READY_FOR_EDITORIAL_REVIEW` | Route to a human editor only when `mayContinue: true`, `previewOnly: false`, `actorGate: "PASS"` and `ledgerRecorded: true` are all present. |
| 200 | `HOLD_FOR_CORRECTION` | Stop; inspect `corrections`, check the intended source, correct and increment the revision before resubmitting. |
| 502 | `AUDIT_UNAVAILABLE` | Stop; the Actor request/report could not be verified. A recorded ledger row is not a successful audit. |
| 503 | `AUDIT_LEDGER_UNAVAILABLE` | Stop; the ledger write is unconfirmed. The Actor may already have run. |

The recorded decision includes `reportId`, `revision`, `auditId`, `counts` and `actorGate`. Verify that report ID and revision match your submitted request. Treat transport failures, unknown decisions, absent fields or unexpected status/body combinations as HOLD. Reconcile the Apify run history and Data Table before retrying an uncertain request; do not automatically retry a potentially charged operation.

The manual preview is not a live webhook result: it sets `previewOnly: true`, `ledgerRecorded: false` and `mayContinue: false`, including for a passing quotation. None of these decisions authorizes publication or replaces editorial review.

## Project and feedback

- [Join the Product Hunt discussion: how do you verify citations in RAG?](https://www.producthunt.com/p/knowledge-ai-exact-citation/how-do-you-verify-ai-generated-citations-in-rag-pipelines) — share practical feedback on quotation attribution and automation.
- [Exact Citation on Apify](https://apify.com/knowledge.ai/knowledge-exact-citation)
- [File an issue for integration feedback](https://github.com/lucasnaca/knowledge-ai-exact-citation-n8n/issues)

This public repository contains the integration workflow and fictional examples, not the underlying proprietary Actor engine. The native n8n gallery submission is a separate review process. Built by **Knowledge.AI**.

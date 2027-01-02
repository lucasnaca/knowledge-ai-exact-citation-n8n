# Five deterministic checks before releasing a RAG workflow

*By Knowledge.AI · January 2027*

A release can look good in conversational testing yet lose critical evidence, misattribute a quote or rely on several records that disappear together. Instead of treating a single score as proof, use separate, narrowly scoped checks.

## A fictional example

Suppose a release must retain two declared anchors: “independent review required” and “audit ledger retained”. There are two mirrored records and a third record hosted independently. The low-cost mirror pair might disappear together.

1. **[Exact Citation](https://apify.com/knowledge.ai/knowledge-exact-citation):** confirm a literal quote occurs in its declared record. Try a credential-free fictional example in the [Citation Lab](https://knowledge-ai-citation-lab.flashybrook512.chatgpt.site).
2. **[Evidence Transit](https://apify.com/knowledge.ai/knowledge-evidence-transit):** compare the required anchors across captured RAG stages and source revisions; hold a release when required evidence is lost.
3. **[Decision Questions](https://apify.com/knowledge.ai/knowledge-decision-questions):** declare possible outcomes, questions, costs and known answers; identify a minimum-cost fixed question set separating different outcomes, or review indistinguishable cases.
4. **[Evidence Resilience](https://apify.com/knowledge.ai/knowledge-evidence-resilience):** declare evidence associations, minimum coverage and shared failure domains; identify minimal sets of domain failures that break declared coverage.
5. **[Evidence Budget](https://apify.com/knowledge.ai/knowledge-evidence-budget):** declare integer costs and required coverage, optionally considering single-domain failures; find the cheapest feasible set or report infeasibility.

## Try it with your own authorized data

Start with the [n8n workflow preview](../README.md) and fictional inputs. The preview replays the Exact Citation contract, not all five tools. Each linked Actor has its own input contract and Apify usage terms. Check current pricing before running. Do not send customer or restricted source data without authorization.

Private synthetic QA exercised the five Actors with expected outcomes. This does not constitute a third-party benchmark. The tools audit literal or explicitly declared relationships; they do not certify factual truth, provenance authenticity, legal rights or clinical correctness.

[Explore the Knowledge.AI portfolio](https://apify.com/knowledge.ai). Feedback or reproducible issues are welcome through the individual Actor Issues tab.

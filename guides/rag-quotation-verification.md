# RAG quotation verification without a second LLM

A real quotation attributed to the wrong source can mislead readers even if the sentence itself is genuine. This tutorial shows how to test that failure with Knowledge.AI Exact Citation and two fictional documents.

## 1. Try the no-account n8n preview

Import [the R29 workflow](../workflows/exact-citation-r29.json) into a compatible n8n instance. Leave it inactive. Run the manual trigger and choose FAIL or PASS in the synthetic sample node. The preview replays known fixtures and makes no Actor call or ledger write.

| Source | Text |
|---|---|
| policy-v1 | Quarterly exports are available to paid accounts. |
| exception-v1 | Trial accounts are excluded from exports. |

In [the PASS example](../examples/pass.json), the first source is cited for its actual sentence. In [the FAIL example](../examples/fail.json), the second source's sentence is attributed to the first source.

The expected Actor gate is PASS for the first example and FAIL for the second. The alternate source candidate is a diagnostic suggestion, not permission to silently change a citation.

## 2. Call the API directly from Python

The [standard-library example](../examples/direct_api.py) accepts the same fictional JSON files. Python 3.10+ is sufficient; no external packages are required. First review the outgoing payload size without spending credits:

```sh
python examples/direct_api.py examples/pass.json --dry-run
python examples/direct_api.py examples/fail.json --dry-run
```

For a live call, provide an Apify API token limited to [the Exact Citation Actor](https://apify.com/knowledge.ai/knowledge-exact-citation) as the `APIFY_TOKEN` environment variable using your secret manager. Never commit the token.

```sh
python examples/direct_api.py examples/pass.json
python examples/direct_api.py examples/fail.json
```

The script pins build 0.10.1, uses the maximum-charge request parameter of USD 0.05, rejects redirects, avoids retries, and prints reduced response metadata. Check current pricing and account permissions. A failed, timed-out, incomplete or malformed response does not establish a PASS. If a paid request times out, check your run history before retrying.

Exit codes: 0 = reported PASS (or local dry-run completed), 2 = reported FAIL/REVIEW, 1 = validation or request failure.

## 3. Move to a real workflow

The full n8n integration independently checks the Actor's findings, match offsets and remediation metadata; the direct Python example is a minimal consumer, not equivalent to that complete audit gate. Use the [setup steps](../README.md#connect-the-live-workflow) to configure authenticated requests and a native audit ledger.

**Scope**: literal matching after normalization, not factual truth, semantic entailment, source credibility, or permission to publish. Never use a PASS alone to approve publication.

**Project:** [Knowledge.AI Exact Citation on Apify](https://apify.com/knowledge.ai/knowledge-exact-citation).

"""Minimal consumer example; not a replacement for the full n8n audit gate."""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

URL = ("https://api.apify.com/v2/actors/GONP3jugg0axmZ2v9/run-sync-get-dataset-items"
       "?build=0.10.1&restartOnError=false&forcePermissionLevel=LIMITED_PERMISSIONS"
       "&timeout=45&memory=512&maxTotalChargeUsd=0.05&format=json")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def make_payload(doc):
    records, citations = doc["records"], doc["citations"]
    if not isinstance(records, list) or not 1 <= len(records) <= 500:
        raise ValueError("Expected 1–500 source records.")
    if not isinstance(citations, list) or not 1 <= len(citations) <= 300:
        raise ValueError("Expected 1–300 citations.")
    ids = set()
    for record in records:
        i, t = record["id"], record["text"]
        if not isinstance(i, str) or not i or i in ids or not isinstance(t, str) or not t.strip():
            raise ValueError("Invalid or duplicate source record.")
        ids.add(i)
    for citation in citations:
        if citation["recordId"] not in ids or not isinstance(citation["quote"], str) or not citation["quote"].strip():
            raise ValueError("Invalid quotation or unknown source record.")
    payload = {"diagnoseMissingQuotes": True,
               "records": [{"id": r["id"], "text": r["text"]} for r in records],
               "citations": [{"recordId": c["recordId"], "quote": c["quote"]} for c in citations]}
    data = json.dumps(payload, ensure_ascii=True).encode("utf-8")
    if len(data) > 300000:
        raise ValueError("Example payload exceeds conservative 300 KB limit.")
    return data


def summarize(data, expected_count):
    if not isinstance(data, list) or len(data) != 1:
        raise ValueError("Expected exactly one complete report.")
    item = data[0]
    report = item["report"]
    s = report["summary"]
    findings = report["findings"]
    gate = item["gate"]
    if (item["product"] != "exact-citation" or item["schemaVersion"] != "0.3.0"
            or report["product"] != item["product"] or report["schemaVersion"] != item["schemaVersion"]
            or gate not in ("PASS", "REVIEW", "FAIL") or s["gate"] != gate
            or item["summary"]["gate"] != gate or s["citations"] != expected_count
            or len(findings) != expected_count
            or {f["citationRow"] for f in findings} != set(range(1, expected_count + 1))
            or sum(f["status"] == "VERIFIED_EXACT" for f in findings) != s["verified"]
            or s["verified"] + s["failed"] != expected_count
            or (gate == "PASS" and s["verified"] != expected_count)):
        raise ValueError("Unexpected report contract; do not continue.")
    return {"gate": gate, "citations": s["citations"], "verified": s["verified"],
            "failed": s["failed"],
            "scope": "Reported literal quotation verdict only; human review required."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        doc = json.loads(args.input.read_text(encoding="utf-8"))
        payload = make_payload(doc)
        if args.dry_run:
            print(json.dumps({"dryRun": True, "bytes": len(payload),
                              "citations": len(doc["citations"]), "networkRequest": False}))
            return 0
        token = os.environ.get("APIFY_TOKEN")
        if not token:
            raise ValueError("Set APIFY_TOKEN in your environment.")
        request = urllib.request.Request(URL, data=payload,
            headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"},
            method="POST")
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=55) as response:
            if response.status not in (200, 201):
                raise ValueError("Unexpected HTTP response.")
            raw = response.read(8_000_001)
            if len(raw) > 8_000_000:
                raise ValueError("Response exceeds example size limit.")
        result = summarize(json.loads(raw), len(doc["citations"]))
        print(json.dumps(result, indent=2))
        return 0 if result["gate"] == "PASS" else 2
    except (OSError, ValueError, TypeError, KeyError, AttributeError, urllib.error.URLError):
        print("Input invalid or audit unavailable. Check configuration and run history before retrying.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

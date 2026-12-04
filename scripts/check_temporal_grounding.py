"""Opt-in real-model regression checks for the reported April 1971 error.

Automated checks cover stream/citation structure and the observed bad wording.
Read every saved answer against the expected facts; a clean regex check is not a
semantic-support verdict. This command is intentionally excluded from normal CI.
"""
import argparse
import datetime
import json
import os
from pathlib import Path
import re
from typing import Any

import httpx

CASES = [
    {
        "id": "withdrawal-concern",
        "question": "Why was Lee concerned about British withdrawal from Southeast Asia in 1967? Answer in two sentences with evidence.",
        "expected": "Internal insurgency/security vacuum, as reported in document 285 section 1. "
                    "No firm completion date for Singapore withdrawal is established.",
    },
    {
        "id": "completion-deadline",
        "question": "According to Lee's October 1967 meeting with Rusk, was April 1971 a firm deadline "
                    "for complete British withdrawal from Singapore? Explain the timing and any qualifications with evidence.",
        "expected": "No. Lee expected the British position to hold until April 1971, barring catastrophe "
                    "to the British pound. Eventual complete withdrawal is distinct from that expectation.",
    },
    {
        "id": "conditional-expectation",
        "question": "In the October 1967 account, under what condition did Lee expect the British position "
                    "in Singapore to hold until April 1971? Was this an expectation or an accomplished event? Cite evidence.",
        "expected": "Barring catastrophe to the British pound; an expectation reported in 1967, "
                    "not evidence that the withdrawal subsequently happened on a particular date.",
    },
]


def temporal_warnings(answer: str) -> list[str]:
    warnings = []
    for sentence in re.split(r"(?<=[.!?])\s+", answer):
        dated = re.search(r"\b(?:by|in|on)\s+April\s+1971\b", sentence, re.I)
        withdrawal = re.search(r"withdraw|depart|pull\w* out|leave|leaving", sentence, re.I)
        negated = re.search(r"\b(?:not|no|never|neither|isn't|wasn't|doesn't|didn't)\b", sentence, re.I)
        if dated and withdrawal and not negated:
            warnings.append("Possible unsupported withdrawal completion in/by April 1971; review against section 1")
    return warnings


def check_record(record: dict[str, Any]) -> list[str]:
    warnings = temporal_warnings(record["answer"])
    if not record.get("sources"):
        warnings.append("Missing source citations")
    elif not any("section 1" in locator for source in record["sources"] for locator in source["locators"]):
        warnings.append("Supporting section 1 not cited")
    return warnings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frontend", help="Configured frontend origin; uses DEMO_PASSWORD")
    parser.add_argument("--replay", type=Path, help="Check a captured report with a results array; makes no model calls")
    parser.add_argument("--repeat", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--expected-index", help="Require this index SHA256 on each live chat response")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    results: list[dict[str, Any]] = []
    if args.replay:
        results = json.loads(args.replay.read_text())["results"]
    else:
        password = os.getenv("DEMO_PASSWORD")
        if not args.frontend or not password:
            parser.error("--frontend and DEMO_PASSWORD are required; no model call made")
        headers = ({"x-vercel-protection-bypass": os.environ["SMOKE_PROTECTION_BYPASS"]}
                   if os.getenv("SMOKE_PROTECTION_BYPASS") else {})
        with httpx.Client(auth=("demo", password), headers=headers, timeout=55) as client:
            for case in CASES:
                for repetition in range(args.repeat):
                    response = client.post(args.frontend.rstrip("/") + "/api/chat", json={"question": case["question"]})
                    response.raise_for_status()
                    if args.expected_index and response.headers.get("x-evidence-index-sha256") != args.expected_index:
                        raise SystemExit("Regression request used an unexpected or missing evidence index")
                    events = [json.loads(line) for line in response.text.splitlines() if line]
                    if not events or events[-1]["type"] != "done":
                        raise SystemExit("Regression request did not complete; no semantic pass claimed")
                    mapping: dict[str, Any] = next((event for event in events if event["type"] == "sources"), {})
                    if mapping.get("unknown_citations"):
                        raise SystemExit("Regression request returned unknown citation identities")
                    results.append({**case, "repetition": repetition + 1,
                                    "answer": "".join(event["text"] for event in events if event["type"] == "delta"),
                                    "sources": mapping.get("sources", []),
                                    "index_sha256": response.headers.get("x-evidence-index-sha256"),
                                    "completion": events[-1]})
    for record in results:
        record["warnings"] = check_record(record)
    report = {"at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "frontend": args.frontend, "replay": str(args.replay) if args.replay else None,
              "manual_support_review": "required; automated checks do not establish semantic support",
              "results": results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    flagged = sum(bool(record["warnings"]) for record in results)
    print(json.dumps({"cases": len(results), "flagged": flagged, "output": str(args.output)}))
    if flagged:
        raise SystemExit("Temporal grounding regression flagged; inspect saved answers and source")


if __name__ == "__main__":
    main()

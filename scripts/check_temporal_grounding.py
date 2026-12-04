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
    {
        "id": "unstated-start-date",
        "question": "Does the October 1967 memorandum establish April 1971 as the date when the process "
                    "of complete British withdrawal began or became inevitable? Separate what the account "
                    "states from what it does not establish, and cite evidence.",
        "expected": "No start date or date of becoming inevitable is established. The account records "
                    "a conditional expectation of holding until April 1971 and eventual withdrawal, "
                    "without dating when the process began or became inevitable.",
    },
]


def temporal_warnings(answer: str) -> list[str]:
    warnings = []
    for sentence in re.split(r"(?<=[.!?])\s+", answer):
        # Flag the observed affirmative 'once/after ... withdrew ... by' form.
        # Do not try to infer general entailment or negate whole sentences:
        # 'no longer credible' did not negate the timing in the failed answer.
        unsupported_sequence = re.search(
            r"\b(?:once|after|when)\b.{0,100}\b(?:withdrew|withdraw\w*)\b.{0,120}\bby\s+April\s+1971\b",
            sentence, re.I,
        )
        if unsupported_sequence:
            warnings.append("Possible unsupported withdrawal completion in/by April 1971; review against section 1")
    return warnings


def check_record(record: dict[str, Any]) -> list[str]:
    warnings = temporal_warnings(record["answer"])
    if record.get("completion", {}).get("finish_reason") != "stop":
        warnings.append("Answer did not finish normally; review incomplete")
    if not record.get("sources"):
        warnings.append("Missing source citations")
    elif not any("section 1" in locator for source in record["sources"] for locator in source["locators"]):
        warnings.append("Supporting section 1 not cited")
    return warnings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frontend", help="Configured frontend origin; uses DEMO_PASSWORD")
    parser.add_argument("--api", help="Direct FastAPI origin; uses API_ACCESS_TOKEN")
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
        token = os.getenv("API_ACCESS_TOKEN")
        if bool(args.frontend) == bool(args.api) or (args.frontend and not password) or (args.api and not token):
            parser.error("Choose --frontend with DEMO_PASSWORD or --api with API_ACCESS_TOKEN; no model call made")
        headers = ({"x-vercel-protection-bypass": os.environ["SMOKE_PROTECTION_BYPASS"]}
                   if os.getenv("SMOKE_PROTECTION_BYPASS") else {})
        if args.api:
            headers["Authorization"] = f"Bearer {token}"
        origin = args.api or args.frontend
        endpoint = str(origin).rstrip("/") + ("/chat" if args.api else "/api/chat")
        with httpx.Client(auth=("demo", str(password)) if args.frontend else None, headers=headers, timeout=55) as client:
            for case in CASES:
                for repetition in range(args.repeat):
                    response = client.post(endpoint, json={"question": case["question"]})
                    response.raise_for_status()
                    if args.expected_index and response.headers.get("x-evidence-index-sha256") != args.expected_index:
                        raise SystemExit("Regression request used an unexpected or missing evidence index")
                    events = [json.loads(line) for line in response.text.splitlines() if line]
                    if not events or events[-1].get("type") != "done" or events[-1].get("finish_reason") != "stop":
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
              "frontend": args.frontend, "api": args.api, "replay": str(args.replay) if args.replay else None,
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

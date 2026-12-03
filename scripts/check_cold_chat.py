"""One paid stream request; verify its cold-start classification using Vercel logs."""
import argparse
import datetime
import json
import os
from pathlib import Path
import subprocess
import time

import httpx


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deployment", required=True)
    parser.add_argument("--frontend", default="https://lky-chatbot-web.vercel.app")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    password = os.environ.get("DEMO_PASSWORD")
    if not password:
        parser.error("DEMO_PASSWORD must be set; no request was made")

    started_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
    started = time.monotonic()
    events = []
    with httpx.stream(
        "POST", args.frontend.rstrip("/") + "/api/chat",
        auth=("demo", password), timeout=55,
        json={"question": "What makes a country resilient? Answer in one sentence."},
    ) as response:
        response.raise_for_status()
        frontend_request_id = response.headers.get("x-vercel-id")
        for line in response.iter_lines():
            if line:
                item = json.loads(line)
                events.append({"type": item["type"], "seconds": round(time.monotonic() - started, 3)})
    report = {
        "deployment_id": args.deployment, "started_at": started_at,
        "frontend_request_id": frontend_request_id, "events": events,
        "invocations": [], "verified_cold": False,
    }
    root = Path(__file__).resolve().parents[1]
    fields = ("timestamp", "requestId", "deploymentId", "requestPath", "httpStatus",
              "pathType", "runtime", "functionStartType", "coldStartDurationMs",
              "functionDurationMs", "peakMemoryMb")
    # Only log reads are retried. Never retry the paid request to manufacture cold evidence.
    for attempt in range(8):
        result = subprocess.run(
            ["npx", "--yes", "vercel@68.5.0", "logs", "function-invocations", "--cwd", "backend",
             "--scope", "vincent-oeis-projects", "--project", "lky-chatbot-api",
             "--deployment", args.deployment, "--since", started_at, "--limit", "20", "--json"],
            cwd=root, capture_output=True, text=True, timeout=30,
        )
        if result.returncode:
            break
        records = [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]
        matches = [record["data"] for record in records if record.get("type") == "invocation"
                   and record["data"].get("requestPath") == "/chat"
                   and record["data"].get("deploymentId") == args.deployment]
        if matches:
            report["invocations"] = [{key: record.get(key) for key in fields} for record in matches]
            report["verified_cold"] = (
                len(matches) == 1 and matches[0].get("functionStartType") == "cold"
                and matches[0].get("httpStatus") == 200
                and matches[0].get("pathType") == "streaming_func"
                and matches[0].get("coldStartDurationMs", -1) > 0
                and any(event["type"] == "delta" for event in events)
                and events[-1]["type"] == "done"
                and events[0]["seconds"] < events[-1]["seconds"]
                and not any(event["type"] == "error" for event in events)
            )
            break
        if attempt < 7:
            time.sleep(2)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"verified_cold": report["verified_cold"], "evidence": str(args.output)}))
    if not report["verified_cold"]:
        raise SystemExit("Cold chat not verified; inspect the saved evidence. No paid retry was made.")


if __name__ == "__main__":
    main()

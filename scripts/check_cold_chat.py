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
    parser.add_argument("--question", default="What makes a country resilient? Answer in one sentence.")
    parser.add_argument("--expected-index", help="Require this loaded index SHA256 on the actual chat response")
    parser.add_argument("--public", action="store_true", help="Verify signed-out public access without Basic auth")
    parser.add_argument("--vercel-bin", type=Path, help="Optional installed Vercel CLI executable; default uses pinned npm package")
    args = parser.parse_args()
    password = os.environ.get("DEMO_PASSWORD")
    if not args.public and not password:
        parser.error("DEMO_PASSWORD must be set; no request was made")
    cli = ["npm"]
    if cache := os.environ.get("npm_config_cache"):
        cli += ["--cache", cache]
    cli += ["exec", "--yes", "--package", "vercel@68.5.0", "--", "vercel"]
    if args.vercel_bin:
        cli = [str(args.vercel_bin.resolve())]
    try:
        preparation = subprocess.run(cli + ["--version"], capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        parser.error("Pinned Vercel CLI unavailable; no paid request was made")
    if preparation.returncode:
        parser.error("Pinned Vercel CLI unavailable; no paid request was made")

    started_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
    started = time.monotonic()
    events = []
    chunks = []
    with httpx.stream(
        "POST", args.frontend.rstrip("/") + "/api/chat",
        auth=None if args.public else ("demo", password or ""), timeout=55,
        headers=({"x-vercel-protection-bypass": os.environ["SMOKE_PROTECTION_BYPASS"]}
                 if os.getenv("SMOKE_PROTECTION_BYPASS") else {}),
        json={"question": args.question},
    ) as response:
        response.raise_for_status()
        frontend_request_id = response.headers.get("x-vercel-id")
        api_request_id = response.headers.get("x-api-request-id", "").rsplit("::", 1)[-1]
        index_hash = response.headers.get("x-evidence-index-sha256")
        buffer = ""
        for chunk in response.iter_text():
            seconds = round(time.monotonic() - started, 3)
            chunks.append({"seconds": seconds, "bytes": len(chunk.encode())})
            buffer += chunk
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                if line:
                    item = json.loads(line)
                    events.append({"type": item["type"], "seconds": seconds, "chunk": len(chunks) - 1})
    report = {
        "deployment_id": args.deployment, "started_at": started_at,
        "frontend_request_id": frontend_request_id, "events": events,
        "api_request_id": api_request_id, "chunks": chunks,
        "invocations": [], "verified_cold": False,
        "loaded_index_sha256": index_hash, "expected_index_sha256": args.expected_index,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    root = Path(__file__).resolve().parents[1]
    fields = ("timestamp", "requestId", "deploymentId", "environment", "requestPath", "httpStatus",
              "pathType", "runtime", "functionStartType", "coldStartDurationMs",
              "functionDurationMs", "peakMemoryMb")
    # Only log reads are retried. Never retry the paid request to manufacture cold evidence.
    for attempt in range(8):
        try:
            result = subprocess.run(
                cli + ["logs", "function-invocations", "--cwd", "backend",
                       "--scope", "vincent-oeis-projects", "--project", "lky-chatbot-api",
                       "--deployment", args.deployment, "--since", started_at, "--limit", "20", "--json"],
                cwd=root, capture_output=True, text=True, timeout=30,
            )
        except (OSError, subprocess.TimeoutExpired):
            break
        if result.returncode:
            break
        records = [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]
        matches = [record["data"] for record in records if record.get("type") == "invocation"
                   and record["data"].get("requestPath") == "/chat"
                   and api_request_id and record["data"].get("requestId") == api_request_id
                   and record["data"].get("deploymentId") == args.deployment]
        if matches:
            report["invocations"] = [{key: record.get(key) for key in fields} for record in matches]
            delta_chunks = {event["chunk"] for event in events if event["type"] == "delta"}
            report["verified_cold"] = (
                len(matches) == 1 and matches[0].get("functionStartType") == "cold"
                and matches[0].get("httpStatus") == 200
                and matches[0].get("pathType") == "streaming_func"
                and matches[0].get("coldStartDurationMs", -1) > 0
                and len(delta_chunks) > 1
                and events[-1]["type"] == "done"
                and chunks[min(delta_chunks)]["seconds"] < chunks[max(delta_chunks)]["seconds"]
                and not any(event["type"] == "error" for event in events)
                and (not args.expected_index or index_hash == args.expected_index)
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

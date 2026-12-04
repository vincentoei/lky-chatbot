"""Import saved NAS search-result reader exports into a metadata-only catalogue.

No network calls, PDF acquisition, embeddings or serving-manifest changes. Input
is the JSON export from `agent-reach read <search-result-url>`; import additional
pages with repeated --input arguments. Never treat metadata as source approval.
"""
import argparse
import csv
import datetime
import hashlib
import json
from pathlib import Path
import re
from typing import Any
from urllib.parse import urlsplit

RECORD = re.compile(r"^\[(.+)\]\((https://www\.nas\.gov\.sg/archivesonline/speeches/record-details/[^\s)]+)\)", re.M)
LINK = re.compile(r"\[[^\n]*?\]\((https://www\.nas\.gov\.sg/archivesonline/data/pdfdoc/[^\s)]+)\)")
DATE = re.compile(r"^(?:(.+?)\s*\|\s*)?(\d{2}/\d{2}/\d{4})\s*$", re.M)
RANGE = re.compile(r"(\d+)\s*[-–]\s*(\d+)\s+of\s+(\d+)\s+items", re.I)


def parse_page(text: str, url: str) -> tuple[list[dict[str, Any]], tuple[int, int, int]]:
    ranges = {tuple(map(int, match)) for match in RANGE.findall(text)}
    if len(ranges) != 1:
        raise ValueError("Missing or conflicting result count; cannot establish page coverage")
    start, end, total = next(iter(ranges))
    matches = list(RECORD.finditer(text))
    if not 1 <= start <= end <= total or len(matches) != end - start + 1:
        raise ValueError("Parsed record count disagrees with the displayed page range")
    rows = []
    for position, match in enumerate(matches):
        section = text[match.end():matches[position + 1].start() if position + 1 < len(matches) else len(text)]
        date = DATE.search(section)
        if date is None:
            raise ValueError(f"Missing covering date for {match[2]}")
        speaker = (date[1] or "").strip()
        agency = next((line.strip() for line in section[date.end():].splitlines()
                       if line.strip() and not line.startswith(("[", "*"))), "")
        links = sorted(set(LINK.findall(section)))
        pdfs = [link for link in links if urlsplit(link).path.lower().endswith(".pdf")]
        html = [link for link in links if urlsplit(link).path.lower().endswith((".htm", ".html"))]
        rows.append({"record_id": urlsplit(match[2]).path.rstrip("/").split("/")[-1],
                     "title": match[1], "speaker": speaker,
                     "event_date": datetime.datetime.strptime(date[2], "%d/%m/%Y").date().isoformat(),
                     "publication_date": "", "agency": agency, "record_url": match[2],
                     "pdf_urls": pdfs, "html_urls": html,
                     "document_number_hint": "",
                     "eligible_for_review": speaker == "Lee, Kuan Yew" and bool(pdfs or html),
                     "selection_reason": "Speaker field matches; content/language/use still require review"
                                         if speaker == "Lee, Kuan Yew" else "No exact Lee speaker attribution in result metadata",
                     "review_status": "metadata-only", "permission_status": "unresolved",
                     "source_pages": [url], "duplicate_candidate_ids": []})
    return rows, (start, end, total)


def main(argv: list[str] | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    records: dict[str, dict[str, Any]] = {}
    pages = []
    appearances = 0
    for path in args.input:
        raw = path.read_bytes()
        exported = json.loads(raw)
        if exported.get("ok") is not True or not exported.get("items"):
            raise ValueError("Reader export did not succeed; no catalogue generated")
        for page in exported["items"]:
            url = page["url"]
            parts = urlsplit(url)
            if parts.scheme != "https" or parts.netloc != "www.nas.gov.sg" or parts.path != "/archivesonline/speeches/search-result":
                raise ValueError("Input is not a NAS speech search-results export")
            rows, (start, end, total) = parse_page(page["text"], url)
            pages.append({"input": path.name, "sha256": hashlib.sha256(raw).hexdigest(),
                          "url": url, "start": start, "end": end, "observed_total": total})
            appearances += len(rows)
            for row in rows:
                previous = records.get(row["record_id"])
                if previous:
                    for field in ("title", "speaker", "event_date", "agency"):
                        if previous[field] != row[field]:
                            raise ValueError(f"Conflicting {field} for {row['record_id']}; review exports")
                    for field in ("source_pages", "pdf_urls", "html_urls"):
                        previous[field] = sorted(set(previous[field] + row[field]))
                else:
                    records[row["record_id"]] = row
    rows = list(records.values())
    for row in rows:
        row["eligible_for_review"] = row["speaker"] == "Lee, Kuan Yew" and bool(row["pdf_urls"] or row["html_urls"])
        links = row["pdf_urls"] + row["html_urls"]
        hints = {hint[1] for link in links if (hint := re.search(r"/pdfdoc/(\d{8,14})(?:/|\.htm)", link))}
        row["document_number_hint"] = next(iter(hints)) if len(hints) == 1 else ""
    for row in rows:
        if row["document_number_hint"]:
            row["duplicate_candidate_ids"] = [other["record_id"] for other in rows
                                              if other["record_id"] != row["record_id"]
                                              and other["document_number_hint"] == row["document_number_hint"]]
    totals = {page["observed_total"] for page in pages}
    # Page ranges alone cannot prove completeness: different queries may overlap
    # or shift while browsing. Completion requires an independently checked crawl.
    report = {"coverage": "partial", "observed_total": next(iter(totals)) if len(totals) == 1 else None,
              "pages_imported": len(pages), "record_appearances": appearances,
              "distinct_records": len(rows), "repeated_record_appearances": appearances - len(rows),
              "eligible_for_review": sum(row["eligible_for_review"] for row in rows),
              "other_or_uncertain_attribution": sum(not row["eligible_for_review"] for row in rows),
              "sources_approved_for_serving": 0, "pages": pages}
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "catalogue.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n")
    (args.output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    with (args.output / "catalogue.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            values = {key: json.dumps(value, ensure_ascii=False) if isinstance(value, list) else str(value)
                      for key, value in row.items()}
            # Quoting CSV alone does not prevent spreadsheet formula execution.
            writer.writerow({key: "'" + value if value.startswith(("=", "+", "-", "@", "\t", "\r")) else value
                             for key, value in values.items()})
    print(json.dumps({key: value for key, value in report.items() if key != "pages"}))
    return report


if __name__ == "__main__":
    main()

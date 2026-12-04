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
from uuid import UUID

RECORD = re.compile(r"^\[(.+)\]\((https://www\.nas\.gov\.sg/archivesonline/speeches/record-details/[^\s)]+)\)", re.M)
LINK = re.compile(r"\[[^\n]*?\]\((https://www\.nas\.gov\.sg/archivesonline/data/pdfdoc/[^\s)]+)\)")
DATE = re.compile(r"^(?:(.+?)\s*\|\s*)?(\d{2}/\d{2}/\d{4})\s*$", re.M)
RANGE = re.compile(r"(\d+)\s*[-–]\s*(\d+)\s+of\s+(\d+)\s+items", re.I)


def normalize_record(metadata: dict[str, Any], url: str, position: int) -> dict[str, Any]:
    flags = []
    raw_date = str(metadata.get("covering_date") or "").strip()
    event_date = ""
    for pattern, output in (("%d/%m/%Y", "%Y-%m-%d"), ("%m/%Y", "%Y-%m"), ("%Y", "%Y")):
        try:
            event_date = datetime.datetime.strptime(raw_date, pattern).strftime(output)
            break
        except ValueError:
            pass
    if not event_date:
        flags.append("missing-covering-date" if not raw_date else "unparsed-covering-date")
    elif len(event_date) != 10:
        flags.append("partial-covering-date")
    title = str(metadata.get("title") or "").strip()
    if not title:
        flags.append("missing-title")
    record_url = str(metadata.get("record_url") or "")
    supplied_id = str(metadata.get("record_id") or "").strip()
    validated_id = ""
    if supplied_id:
        try:
            validated_id = str(UUID(supplied_id))
        except ValueError:
            flags.append("invalid-supplied-record-id")
    parts = urlsplit(record_url)
    prefix = "/archivesonline/speeches/record-details/"
    valid_url = (parts.scheme == "https" and parts.netloc == "www.nas.gov.sg"
                 and parts.path.startswith(prefix) and bool(parts.path[len(prefix):].strip("/")))
    if valid_url:
        identity = parts.path.rstrip("/").split("/")[-1]
        identity_basis = "record-url"
        if validated_id and identity.lower() != validated_id:
            flags.append("record-id-conflict")
    else:
        flags.append("missing-or-invalid-record-url")
        if validated_id:
            identity, identity_basis = validated_id, "supplied-checkbox-id"
        else:
            # A placeholder preserves unknown metadata, never a fabricated NAS
            # identity/link. Include raw metadata so changed rows cannot collide
            # merely because they occupy the same page position in two exports.
            seed = json.dumps([url, position, metadata], ensure_ascii=False, sort_keys=True)
            identity = "unresolved-" + hashlib.sha256(seed.encode()).hexdigest()[:20]
            identity_basis = "unresolved-placeholder"
    speaker = str(metadata.get("speaker") or "").strip()
    pdfs = list(metadata.get("pdf_urls") or [])
    html = list(metadata.get("html_urls") or [])
    return {"record_id": identity, "supplied_record_id": supplied_id, "record_id_basis": identity_basis,
            "title": title, "speaker": speaker,
            "event_date": event_date, "event_date_raw": raw_date,
            "publication_date": "", "agency": str(metadata.get("agency") or "").strip(),
            "record_url": record_url, "pdf_urls": pdfs, "html_urls": html,
            "document_number_hint": "",
            "eligible_for_review": speaker == "Lee, Kuan Yew" and valid_url and bool(title and (pdfs or html))
                                   and "record-id-conflict" not in flags,
            "selection_reason": "Speaker field matches; content/language/use still require review"
                                if speaker == "Lee, Kuan Yew" else "No exact Lee speaker attribution in result metadata",
            "review_status": "metadata-only", "permission_status": "unresolved",
            "source_pages": [url], "duplicate_candidate_ids": [], "duplicate_reasons": {}, "metadata_flags": flags}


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
        rows.append(normalize_record({"title": match[1], "speaker": speaker, "covering_date": date[2],
                                      "agency": agency, "record_url": match[2], "pdf_urls": pdfs, "html_urls": html}, url, position))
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
            if "records" in page:
                start, end, total = (page["range"][key] for key in ("start", "end", "total"))
                if not 1 <= start <= end <= total or len(page["records"]) != end - start + 1:
                    raise ValueError("Structured record count disagrees with displayed page range")
                rows = [normalize_record(record, url, position) for position, record in enumerate(page["records"])]
            else:
                rows, (start, end, total) = parse_page(page["text"], url)
            pages.append({"input": path.name, "sha256": hashlib.sha256(raw).hexdigest(),
                          "url": url, "start": start, "end": end, "observed_total": total})
            appearances += len(rows)
            for row in rows:
                previous = records.get(row["record_id"])
                if previous:
                    for field in ("title", "speaker", "event_date", "event_date_raw", "agency"):
                        if previous[field] != row[field]:
                            raise ValueError(f"Conflicting {field} for {row['record_id']}; review exports")
                    for field in ("source_pages", "pdf_urls", "html_urls"):
                        previous[field] = sorted(set(previous[field] + row[field]))
                else:
                    records[row["record_id"]] = row
    rows = list(records.values())
    for row in rows:
        row["eligible_for_review"] = (row["speaker"] == "Lee, Kuan Yew" and bool(row["title"])
                                      and "missing-or-invalid-record-url" not in row["metadata_flags"]
                                      and "record-id-conflict" not in row["metadata_flags"]
                                      and bool(row["pdf_urls"] or row["html_urls"]))
        links = row["pdf_urls"] + row["html_urls"]
        hints = {hint[1] for link in links if (hint := re.search(r"/pdfdoc/(\d{8,14})(?:/|\.htm)", link))}
        row["document_number_hint"] = next(iter(hints)) if len(hints) == 1 else ""
    groups: dict[tuple[str, str], set[str]] = {}
    for row in rows:
        keys = [("shared-attachment", link) for link in row["pdf_urls"] + row["html_urls"]]
        if row["document_number_hint"]:
            keys.append(("shared-document-number-hint", row["document_number_hint"]))
        if row["title"] and row["speaker"] and row["event_date"]:
            title = "".join(char for char in row["title"].casefold() if char.isalnum())
            keys.append(("same-title-speaker-date", json.dumps([title, row["speaker"], row["event_date"]])))
        for key in keys:
            groups.setdefault(key, set()).add(row["record_id"])
    for (reason, _), identities in groups.items():
        for identity in identities:
            for other in sorted(identities - {identity}):
                records[identity]["duplicate_reasons"].setdefault(other, []).append(reason)
    for row in rows:
        row["duplicate_candidate_ids"] = sorted(row["duplicate_reasons"])
    totals = {page["observed_total"] for page in pages}
    # Page ranges alone cannot prove completeness: different queries may overlap
    # or shift while browsing. Completion requires an independently checked crawl.
    report = {"coverage": "partial", "observed_total": next(iter(totals)) if len(totals) == 1 else None,
              "pages_imported": len(pages), "record_appearances": appearances,
              "distinct_records": len(rows), "repeated_record_appearances": appearances - len(rows),
              "eligible_for_review": sum(row["eligible_for_review"] for row in rows),
              "other_or_uncertain_attribution": sum(row["speaker"] != "Lee, Kuan Yew" for row in rows),
              "records_with_metadata_flags": sum(bool(row["metadata_flags"]) for row in rows),
              "duplicate_candidate_records": sum(bool(row["duplicate_candidate_ids"]) for row in rows),
              "sources_approved_for_serving": 0, "pages": pages}
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "catalogue.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n")
    (args.output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    with (args.output / "catalogue.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            values = {key: json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else str(value)
                      for key, value in row.items()}
            # Quoting CSV alone does not prevent spreadsheet formula execution.
            writer.writerow({key: "'" + value if value.startswith(("=", "+", "-", "@", "\t", "\r")) else value
                             for key, value in values.items()})
    print(json.dumps({key: value for key, value in report.items() if key != "pages"}))
    return report


if __name__ == "__main__":
    main()

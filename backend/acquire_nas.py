"""Acquire a bounded, resumable NAS review batch; never approve or embed it."""
import argparse
from collections import defaultdict
import datetime
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
import time
from typing import Any
from urllib.parse import urlsplit
from uuid import UUID

import httpx
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from corpus import digest
from prepare import save_json

TOPIC_HINTS = {
    "education": r"educat|school|teacher|universit|student|language|talent",
    "economics": r"econom|industr|trade|investment|business|financ|worker|labour|productiv",
    "governance": r"govern|polic|leadership|democra|civil service|parliament|corrupt",
    "geopolitics": r"asia|asean|world|international|commonwealth|foreign|security",
    "family": r"family|women|parent|child|marri|mother|father",
    "resilience": r"crisis|surviv|future|challenge|adapt|recess|training|youth",
}
MONTHS = {name: number for number, name in enumerate(
    ('jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'), 1)}


def header_dates(text: str) -> list[str]:
    month = r'(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\.?'
    patterns = [(rf'\b(\d{{1,2}})(?:st|nd|rd|th)?[\s,\-]+{month}[\s,\-]+(\d{{4}}|\d{{2}})\b', (1, 2, 3)),
                (rf'\b{month}[\s,\-]+(\d{{1,2}})(?:st|nd|rd|th)?[\s,\-]+(\d{{4}}|\d{{2}})\b', (2, 1, 3))]
    dates = set()
    for pattern, (day, name, year) in patterns:
        for match in re.finditer(pattern, text[:1200], re.I):
            value = int(match[year])
            if value < 100:
                value += 1900 if value >= 50 else 2000
            try:
                dates.add(datetime.date(value, MONTHS[match[name][:3].lower()], int(match[day])).isoformat())
            except ValueError:
                pass
    return sorted(dates)


def select(catalogue: list[dict[str, Any]], existing: set[str], limit: int,
           *, html_only: bool = False) -> list[dict[str, Any]]:
    decades: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in catalogue:
        available = bool(row['html_urls']) and not row['pdf_urls'] if html_only else bool(row['pdf_urls'])
        if row["record_id"] in existing or not row["eligible_for_review"] or not available:
            continue
        if row["speaker"] != "Lee, Kuan Yew" or row.get("metadata_flags"):
            continue
        identity = str(UUID(row["record_id"]))
        expected = f"https://www.nas.gov.sg/archivesonline/speeches/record-details/{identity}"
        if row["record_url"].rstrip('/') != expected:
            raise ValueError("Record URL does not match its source identity")
        datetime.date.fromisoformat(row["event_date"])
        hints = [topic for topic, pattern in TOPIC_HINTS.items() if re.search(pattern, row["title"], re.I)]
        candidate = {**row, "title_topic_hints": hints}
        decades[row["event_date"][:3]].append(candidate)
    for group in decades.values():
        group.sort(key=lambda row: (-len(row["title_topic_hints"]),
                                   bool(re.search(r"interview|press conference|translation|transcript of speeches|joint|reply|message|summary", row["title"], re.I)),
                                   row["event_date"], row["record_id"]))
    selected: list[dict[str, Any]] = []
    while len(selected) < limit and any(decades.values()):
        for decade in sorted(decades):
            if decades[decade] and len(selected) < limit:
                selected.append(decades[decade].pop(0))
    return selected


def retrieve(url: str, path: Path, client: httpx.Client, delay: float) -> tuple[bytes | None, dict[str, Any]]:
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc != "www.nas.gov.sg" or not parts.path.startswith('/archivesonline/data/pdfdoc/'):
        raise ValueError("Only original NAS archive attachments may be acquired")
    if path.exists():
        return path.read_bytes(), {'download': 'cached'}
    time.sleep(delay)
    with client.stream("GET", url) as response:
        details: dict[str, Any] = {'http_status': response.status_code}
        if action := response.headers.get('x-amzn-waf-action'):
            details['waf_action'] = action
        if response.status_code in (401, 403, 429, 503) or details.get('waf_action') in ('challenge', 'captcha'):
            return None, {**details, 'status': 'archive-access-stopped'}
        if response.status_code != 200:
            return None, {**details, 'status': 'attachment-unavailable'}
        chunks: list[bytes] = []
        size = 0
        for chunk in response.iter_bytes():
            size += len(chunk)
            if size > 20_000_000:
                return None, {**details, 'status': 'attachment-too-large'}
            chunks.append(chunk)
        return b''.join(chunks), {**details, 'download': 'downloaded'}


def acquisition(row: dict[str, Any], cache: Path, client: httpx.Client, delay: float) -> dict[str, Any]:
    identity = row["record_id"]
    url = row["pdf_urls"][0]
    result = {"record_id": identity, "title": row["title"], "event_date": row["event_date"],
              "publication_date": None, "record_url": row["record_url"], "pdf_url": url,
              "access_date": datetime.date.today().isoformat(), "title_topic_hints": row["title_topic_hints"],
              "status": "queued", "approved_for_serving": False}
    path = cache / "pdfs" / f"{identity}.pdf"
    raw, details = retrieve(url, path, client, delay)
    result.update(details)
    if raw is None:
        return result
    if not raw.lstrip().startswith(b'%PDF-'):
        return {**result, 'status': 'unexpected-non-pdf-response'}
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_bytes(raw)
    reader = PdfReader(io.BytesIO(raw))
    if len(reader.pages) > 300:
        result["status"] = "long-document-review-required"
        return result
    pages = [page.extract_text() or '' for page in reader.pages]
    page_path = path.with_name(f"{identity}-pages.json")
    if page_path.exists():
        if json.loads(page_path.read_bytes()) != pages:
            raise ValueError(f"{identity}: cached extraction changed; renewed review required")
    else:
        page_path.write_text(json.dumps(pages, ensure_ascii=False))
    result.update(pdf_sha256=digest(raw), pdf_bytes=len(raw), pdf_pages=len(pages),
                  pages_sha256=digest(page_path.read_bytes()), extracted_characters=sum(map(len, pages)),
                  extraction_method="pypdf 7.2.0; no OCR or wording correction")
    dates = header_dates(pages[0]) if pages else []
    result['observed_header_dates'] = dates
    if re.search(r"NOT\s+FOR\s+GENERAL\s+RELEASE|\bCONFIDENTIAL\b|\bSECRET\b", '\n'.join(pages[:1]), re.I):
        result["status"] = "source-specific-use-review-required"
    elif sum(map(len, pages)) < 250:
        result["status"] = "little-extractable-text-review-required"
    elif dates and row['event_date'] not in dates:
        result['status'] = 'attachment-date-conflict-review-required'
    else:
        result["status"] = "extracted-awaiting-review"
    return result


class ArchiveParagraphs(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.paragraphs: list[str] = []
        self.current: list[str] = []
        self.in_paragraph = False
        self.ignored = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ('head', 'script', 'style'):
            self.ignored += 1
        if not self.ignored and tag in ('p', 'li', 'div'):
            self.flush()
            self.in_paragraph = True
        if not self.ignored and tag == 'br' and self.in_paragraph:
            self.current.append(' ')

    def handle_endtag(self, tag: str) -> None:
        if tag in ('head', 'script', 'style'):
            self.ignored = max(0, self.ignored - 1)
        if not self.ignored and tag in ('p', 'li', 'div'):
            self.flush()
            self.in_paragraph = False

    def handle_data(self, data: str) -> None:
        if self.in_paragraph and not self.ignored:
            self.current.append(data)

    def flush(self) -> None:
        text = ' '.join(''.join(self.current).split())
        if text:
            self.paragraphs.append(text)
        self.current.clear()


def acquire_html(row: dict[str, Any], cache: Path, client: httpx.Client, delay: float) -> dict[str, Any]:
    identity, url = row['record_id'], row['html_urls'][0]
    result = {"record_id": identity, "title": row["title"], "event_date": row["event_date"],
              "publication_date": None, "record_url": row["record_url"], "html_url": url,
              "access_date": datetime.date.today().isoformat(), "title_topic_hints": row["title_topic_hints"],
              "status": "queued", "approved_for_serving": False}
    path = cache / 'html' / f'{identity}.html'
    raw, details = retrieve(url, path, client, delay)
    result.update(details)
    if raw is None:
        return result
    if b'<html' not in raw[:4096].lower():
        return {**result, 'status': 'unexpected-non-html-response'}
    declared = re.search(r'charset\s*=\s*["\']?([\w-]+)', raw[:4096].decode('ascii', errors='ignore'), re.I)
    encoding = declared[1] if declared else 'utf-8'
    try:
        text = raw.decode(encoding)
    except (UnicodeDecodeError, LookupError):
        text, encoding = raw.decode('cp1252'), 'cp1252'
    parser = ArchiveParagraphs()
    parser.feed(text)
    parser.flush()
    paragraphs = parser.paragraphs
    dates = header_dates(' '.join(paragraphs[:10]))
    if not paragraphs:
        return {**result, 'status': 'unexpected-non-html-response'}
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_bytes(raw)
    paragraph_path = path.with_name(f'{identity}-paragraphs.json')
    if paragraph_path.exists():
        if json.loads(paragraph_path.read_text()) != paragraphs:
            raise ValueError('HTML extraction changed; renewed review required')
    else:
        paragraph_path.write_text(json.dumps(paragraphs, ensure_ascii=False))
    result.update(html_sha256=digest(raw), html_bytes=len(raw), html_paragraphs=len(paragraphs),
                  paragraphs_sha256=digest(paragraph_path.read_bytes()), encoding_used=encoding,
                  observed_header_dates=dates, extracted_characters=sum(map(len, paragraphs)),
                  extraction_method='stdlib HTMLParser p/li/div blocks; declared charset or strict cp1252 fallback; whitespace joined')
    if re.search(r'NOT\s+FOR\s+GENERAL\s+RELEASE|\bCONFIDENTIAL\b|\bSECRET\b', ' '.join(paragraphs[:10]), re.I):
        result['status'] = 'source-specific-use-review-required'
    elif dates and row['event_date'] not in dates:
        result['status'] = 'attachment-date-conflict-review-required'
    elif result['extracted_characters'] < 250:
        result['status'] = 'little-extractable-text-review-required'
    else:
        result['status'] = 'extracted-awaiting-review'
    return result


def main(argv: list[str] | None = None, *, transport: httpx.BaseTransport | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogue", type=Path, default=Path('../docs/evidence/issue-4-nas/catalogue.json'))
    parser.add_argument("--manifest", type=Path, default=Path('corpus/manifest.json'))
    parser.add_argument("--cache", type=Path, default=Path('.cache/nas'))
    parser.add_argument("--report", type=Path, required=True)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--limit", type=int, default=150)
    selection.add_argument("--selection", type=Path, help="Replay the exact IDs in a saved acquisition report")
    parser.add_argument("--delay", type=float, default=1.0)
    parser.add_argument("--plan-only", action='store_true')
    parser.add_argument('--html-only', action='store_true', help='Select HTML-only records without PDF attachments')
    args = parser.parse_args(argv)
    if not 1 <= args.limit <= 1200 or not 0 <= args.delay <= 60:
        parser.error("Use a batch limit of 1–1200 and a request delay of 0–60 seconds")
    manifest = json.loads(args.manifest.read_text())['sources']
    existing = {row['id'].removeprefix('nas-') for row in manifest if row['id'].startswith('nas-')}
    catalogue = json.loads(args.catalogue.read_text())
    if args.selection:
        pinned = json.loads(args.selection.read_text())
        if pinned['catalogue_sha256'] != digest(args.catalogue.read_bytes()):
            raise ValueError('The pinned catalogue changed; review before acquisition')
        ids = [row['record_id'] for row in pinned['records']]
        if not ids or len(ids) != len(set(ids)) or len(ids) > 1200:
            raise ValueError('Pinned selection requires 1–1200 distinct source IDs')
        by_id = {row['record_id']: row for row in catalogue}
        rows = [candidate for identity in ids for candidate in select([by_id[identity]], set(), 1, html_only=args.html_only)]
        if len(rows) != len(ids):
            raise ValueError('A pinned source is no longer eligible for acquisition')
    else:
        rows = select(catalogue, existing, args.limit, html_only=args.html_only)
    report: dict[str, Any] = {"kind": "offline review queue; metadata hints are not verified topic coverage",
                              "catalogue_sha256": digest(args.catalogue.read_bytes()), "selected": len(rows),
                              "input_manifest_sha256": digest(args.manifest.read_bytes()),
                              "existing_nas_sources": len(existing), "explicit_selection": bool(args.selection),
                              "completed": False, "records": []}
    save_json(args.report, report)
    known_pdf_hashes: dict[str, str] = {}
    for path in sorted((args.cache / 'pdfs').glob('*.pdf')):
        known_pdf_hashes.setdefault(digest(path.read_bytes()), path.stem)
    with httpx.Client(transport=transport, timeout=30, follow_redirects=False) as client:
        for row in rows:
            if args.plan_only:
                result = {**row, "status": "queued", "approved_for_serving": False}
            else:
                try:
                    result = (acquire_html if args.html_only else acquisition)(row, args.cache, client, args.delay)
                except (httpx.HTTPError, PdfReadError, ValueError, OSError) as error:
                    report['stop_reason'] = f"{row['record_id']}: {type(error).__name__}; inspect cache before resuming"
                    save_json(args.report, report)
                    raise
                if 'pdf_sha256' in result:
                    previous = known_pdf_hashes.setdefault(result['pdf_sha256'], result['record_id'])
                    if previous != result['record_id']:
                        result.update(status='duplicate-attachment-review-required', duplicate_of=previous)
            report['records'].append(result)
            save_json(args.report, report)
            print(json.dumps({key: result[key] for key in ('record_id', 'status')}), flush=True)
            if result['status'] in ('archive-access-stopped', 'unexpected-non-pdf-response', 'unexpected-non-html-response'):
                report['stop_reason'] = result['status']
                break
        else:
            report['completed'] = True
    save_json(args.report, report)
    return report


if __name__ == '__main__':
    main()

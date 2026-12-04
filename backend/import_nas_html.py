"""Validate browser-exported NAS HTML into the private review cache, without network calls."""
import argparse
import base64
import json
from pathlib import Path
from typing import Any

import httpx

from acquire_nas import acquire_html, select
from corpus import digest
from prepare import save_json


class OfflineArchive(httpx.BaseTransport):
    def handle_request(self, request: httpx.Request) -> httpx.Response:
        raise ValueError('Browser import never makes archive requests')


def main(argv: list[str] | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, action='append', required=True)
    parser.add_argument('--catalogue', type=Path, default=Path('../docs/evidence/issue-4-nas/catalogue.json'))
    parser.add_argument('--cache', type=Path, default=Path('.cache/nas'))
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args(argv)
    catalogue = {row['record_id']: row for row in json.loads(args.catalogue.read_text())}
    records: dict[str, tuple[dict[str, Any], bytes]] = {}
    inputs = []
    for path in args.input:
        payload = json.loads(path.read_text())
        if payload['schema_version'] != 1 or payload['catalogue_sha256'] != digest(args.catalogue.read_bytes()):
            raise ValueError('Browser export does not match the pinned catalogue')
        inputs.append({'file': path.name, 'sha256': digest(path.read_bytes()),
                       'completed': payload.get('completed'), 'stop_reason': payload.get('stop_reason')})
        for record in payload['records']:
            if 'body_base64' not in record:
                continue
            identity = record['record_id']
            row = catalogue[identity]
            if record['url'] not in row['html_urls']:
                raise ValueError('Browser source URL is not the catalogued attachment')
            candidates = select([row], set(), 1, html_only=True)
            if not candidates:
                raise ValueError('Browser source is not an eligible HTML-only record')
            raw = base64.b64decode(record['body_base64'], validate=True)
            if not raw or len(raw) > 20_000_000 or b'<html' not in raw[:4096].lower():
                raise ValueError('Browser attachment is empty, oversized or not HTML')
            existing = args.cache / 'html' / f'{identity}.html'
            if existing.exists() and existing.read_bytes() != raw:
                raise ValueError('Cached source changed; renewed review required')
            if identity in records and records[identity][1] != raw:
                raise ValueError('Browser exports conflict for the same source')
            records[identity] = (candidates[0], raw)
    if not records:
        raise ValueError('No acquired HTML sources in the browser export')
    # Validate every input before placing original bytes in the review cache.
    report: dict[str, Any] = {'kind': 'browser-acquired HTML; content review still required',
                              'network_calls': 0, 'inputs': inputs, 'records': []}
    with httpx.Client(transport=OfflineArchive()) as client:
        for identity, (row, raw) in records.items():
            path = args.cache / 'html' / f'{identity}.html'
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.exists():
                path.write_bytes(raw)
            report['records'].append(acquire_html(row, args.cache, client, 0))
    save_json(args.report, report)
    print(json.dumps({'imported': len(records), 'network_calls': 0, 'sources_approved_for_serving': 0}))
    return report


if __name__ == '__main__':
    main()

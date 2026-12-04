"""Import a browser-acquired source artifact at the offline corpus boundary."""
import base64
import hashlib
import json

import pytest

from tests.test_acquire_nas import catalogue_row


def test_browser_export_import_preserves_exact_bytes_and_keeps_sources_unapproved(tmp_path):
    from import_nas_html import main

    identity = '73cd4052-115d-11e3-83d5-0050568939ad'
    row = catalogue_row(identity, '2005-04-04', 'Synthetic public policy speech')
    row.update(pdf_urls=[], html_urls=['https://www.nas.gov.sg/archivesonline/data/pdfdoc/2005040401.htm'])
    catalogue = tmp_path / 'catalogue.json'
    catalogue.write_text(json.dumps([row]))
    raw = ('<html><meta charset="windows-1252"><body><p>LEE KUAN YEW ON 4 APRIL 2005</p>'
           '<div><span>The school’s teachers and students discuss public policy. This is a synthetic fixture '
           'for checking source provenance and preserving the text in the archive. '
           'It is not a historical quotation and must not be presented as an actual speech by a real person.</span></div></body></html>').encode('cp1252')
    exported = tmp_path / 'browser.json'
    exported.write_text(json.dumps({'schema_version': 1, 'catalogue_sha256': hashlib.sha256(catalogue.read_bytes()).hexdigest(),
                                   'records': [{'record_id': identity, 'url': row['html_urls'][0],
                                                'body_base64': base64.b64encode(raw).decode()}]}))
    cache, report = tmp_path / 'private', tmp_path / 'report.json'
    args = ['--input', str(exported), '--catalogue', str(catalogue), '--cache', str(cache), '--report', str(report)]
    main(args)
    assert (cache / 'html' / f'{identity}.html').read_bytes() == raw
    result = json.loads(report.read_text())
    assert result['records'][0]['html_sha256'] == hashlib.sha256(raw).hexdigest()
    assert result['records'][0]['approved_for_serving'] is False
    assert result['network_calls'] == 0
    paragraphs = json.loads((cache / 'html' / f'{identity}-paragraphs.json').read_text())
    assert len(paragraphs) == 2
    assert paragraphs[1].startswith('The school’s teachers')
    assert 'The school' not in report.read_text()
    before = (cache / 'html' / f'{identity}.html').read_bytes()
    payload = json.loads(exported.read_text())
    payload['records'][0]['url'] = 'https://example.org/not-the-archive.htm'
    exported.write_text(json.dumps(payload))
    with pytest.raises(ValueError, match='catalogued attachment'):
        main(args)
    assert (cache / 'html' / f'{identity}.html').read_bytes() == before

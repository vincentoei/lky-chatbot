"""Acquisition artifacts and external HTTP boundary; source content is synthetic."""
import hashlib
import io
import json

import httpx
import pytest
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject


def pdf_fixture(heading="SYNTHETIC SPEECH BY LEE KUAN YEW"):
    writer = PdfWriter()
    page = writer.add_blank_page(width=600, height=800)
    font = DictionaryObject({NameObject('/Type'): NameObject('/Font'), NameObject('/Subtype'): NameObject('/Type1'),
                             NameObject('/BaseFont'): NameObject('/Helvetica')})
    page[NameObject('/Resources')] = DictionaryObject({NameObject('/Font'): DictionaryObject({NameObject('/F1'): font})})
    stream = DecodedStreamObject()
    stream.set_data(b'BT /F1 12 Tf 50 700 Td (' + heading.encode() + b') Tj 0 -20 Td '
                    b'(The teachers and the schools will prepare the students for the work of the future.) Tj 0 -20 Td '
                    b'(This synthetic example discusses learning and public service. It is a test fixture, not a historical quotation or evidence of any actual speech.) Tj ET')
    page[NameObject('/Contents')] = writer._add_object(stream)
    output = io.BytesIO()
    writer.write(output)
    return output.getvalue()


def catalogue_row(identity, date, title):
    return {"record_id": identity, "title": title, "event_date": date, "speaker": "Lee, Kuan Yew",
            "record_url": f"https://www.nas.gov.sg/archivesonline/speeches/record-details/{identity}",
            "eligible_for_review": True, "metadata_flags": [], "duplicate_candidate_ids": [],
            "pdf_urls": [f"https://www.nas.gov.sg/archivesonline/data/pdfdoc/{identity}.pdf"], "html_urls": []}


def test_acquisition_preserves_source_identity_and_cached_text_without_approving_it(tmp_path):
    from acquire_nas import main

    identity = "73cd4052-115d-11e3-83d5-0050568939ad"
    row = catalogue_row(identity, "1959-08-15", "Speech by Lee Kuan Yew to teachers")
    catalogue = tmp_path / "catalogue.json"
    catalogue.write_text(json.dumps([row]))
    manifest = tmp_path / "manifest.json"
    manifest.write_text('{"sources":[]}')
    cache, report = tmp_path / "private", tmp_path / "report.json"
    raw = pdf_fixture()
    requests = []

    def archive(request):
        requests.append(str(request.url))
        return httpx.Response(200, content=raw, headers={"content-type": "application/pdf"})

    args = ["--catalogue", str(catalogue), "--manifest", str(manifest), "--cache", str(cache),
            "--report", str(report), "--limit", "1", "--delay", "0"]
    main(args, transport=httpx.MockTransport(archive))
    result = json.loads(report.read_text())
    assert requests == row["pdf_urls"]
    record = result["records"][0]
    assert record["record_id"] == identity and record["event_date"] == "1959-08-15"
    assert record["pdf_sha256"] == hashlib.sha256(raw).hexdigest()
    assert record["status"] == "extracted-awaiting-review"
    assert record["approved_for_serving"] is False
    text_path = cache / "pdfs" / f"{identity}-pages.json"
    pages = json.loads(text_path.read_text())
    assert "teachers and the schools" in pages[0]
    assert "The teachers" not in report.read_text()
    original = text_path.read_bytes()

    def no_network(request):
        raise AssertionError("An unchanged cached source must not be downloaded again")

    main(args, transport=httpx.MockTransport(no_network))
    assert text_path.read_bytes() == original
    assert manifest.read_text() == '{"sources":[]}'


def test_duplicate_attachments_are_flagged_instead_of_counted_as_distinct_evidence(tmp_path):
    from acquire_nas import main

    ids = ["73cd4052-115d-11e3-83d5-0050568939ad", "73fa99f6-115d-11e3-83d5-0050568939ad"]
    catalogue = tmp_path / "catalogue.json"
    catalogue.write_text(json.dumps([catalogue_row(i, "1959-08-15", "Synthetic teachers' speech") for i in ids]))
    manifest = tmp_path / "manifest.json"
    manifest.write_text('{"sources":[]}')
    raw = pdf_fixture()
    report = main(["--catalogue", str(catalogue), "--manifest", str(manifest), "--cache", str(tmp_path / "private"),
                   "--report", str(tmp_path / "report.json"), "--limit", "2", "--delay", "0"],
                  transport=httpx.MockTransport(lambda request: httpx.Response(200, content=raw)))
    assert report['records'][0]['status'] == 'extracted-awaiting-review'
    assert report['records'][1]['status'] == 'duplicate-attachment-review-required'
    assert report['records'][1]['duplicate_of'] == ids[0]


def test_an_attachment_with_a_different_header_date_requires_metadata_review(tmp_path):
    from acquire_nas import main

    identity = '73cd4052-115d-11e3-83d5-0050568939ad'
    catalogue = tmp_path / 'catalogue.json'
    catalogue.write_text(json.dumps([catalogue_row(identity, '2001-09-10', 'Synthetic award speech')]))
    manifest = tmp_path / 'manifest.json'
    manifest.write_text('{"sources":[]}')
    raw = pdf_fixture('SYNTHETIC INTERVIEW WITH LEE KUAN YEW ON 6 SEPTEMBER 2001')
    report = main(['--catalogue', str(catalogue), '--manifest', str(manifest), '--cache', str(tmp_path / 'private'),
                   '--report', str(tmp_path / 'report.json'), '--limit', '1', '--delay', '0'],
                  transport=httpx.MockTransport(lambda request: httpx.Response(200, content=raw)))
    record = report['records'][0]
    assert record['event_date'] == '2001-09-10'
    assert record['observed_header_dates'] == ['2001-09-06']
    assert record['status'] == 'attachment-date-conflict-review-required'
    assert record['approved_for_serving'] is False


@pytest.mark.parametrize('status,headers', [(403, {}), (202, {'x-amzn-waf-action': 'challenge'})])
def test_access_block_saves_the_partial_batch_and_makes_no_further_archive_requests(tmp_path, status, headers):
    from acquire_nas import main

    ids = ['73cd4052-115d-11e3-83d5-0050568939ad', '73fa99f6-115d-11e3-83d5-0050568939ad',
           '72f820c8-115d-11e3-83d5-0050568939ad']
    catalogue = tmp_path / 'catalogue.json'
    catalogue.write_text(json.dumps([catalogue_row(i, f'{year}-08-15', 'Synthetic speech')
                                    for i, year in zip(ids, (1959, 1969, 1979), strict=True)]))
    manifest = tmp_path / 'manifest.json'
    manifest.write_text('{"sources":[]}')
    calls = []
    raw = pdf_fixture()

    def archive(request):
        calls.append(str(request.url))
        return httpx.Response(200, content=raw) if len(calls) == 1 else httpx.Response(status, text='Verification required', headers=headers)

    cache = tmp_path / 'private'
    report = main(['--catalogue', str(catalogue), '--manifest', str(manifest), '--cache', str(cache),
                   '--report', str(tmp_path / 'report.json'), '--limit', '3', '--delay', '0'],
                  transport=httpx.MockTransport(archive))
    assert len(calls) == 2 and len(report['records']) == 2
    assert report['completed'] is False and report['stop_reason'] == 'archive-access-stopped'
    assert (cache / 'pdfs' / f'{ids[0]}.pdf').read_bytes() == raw
    assert not (cache / 'pdfs' / f'{ids[2]}.pdf').exists()


def test_explicit_batch_can_be_reproduced_after_the_serving_manifest_grows(tmp_path):
    from acquire_nas import main

    identity = '73cd4052-115d-11e3-83d5-0050568939ad'
    catalogue = tmp_path / 'catalogue.json'
    catalogue.write_text(json.dumps([catalogue_row(identity, '1959-08-15', 'Synthetic speech')]))
    manifest = tmp_path / 'manifest.json'
    manifest.write_text('{"sources":[]}')
    cache, report = tmp_path / 'private', tmp_path / 'first.json'
    raw = pdf_fixture()
    args = ['--catalogue', str(catalogue), '--manifest', str(manifest), '--cache', str(cache), '--delay', '0']
    main([*args, '--report', str(report)], transport=httpx.MockTransport(lambda request: httpx.Response(200, content=raw)))
    manifest.write_text(json.dumps({'sources': [{'id': f'nas-{identity}'}]}))

    def no_network(request):
        raise AssertionError('A pinned replay uses the existing cached attachment')

    result = main([*args, '--selection', str(report), '--report', str(tmp_path / 'replayed.json')],
                  transport=httpx.MockTransport(no_network))
    assert [row['record_id'] for row in result['records']] == [identity]
    assert result['records'][0]['pdf_sha256'] == hashlib.sha256(raw).hexdigest()


def test_html_only_source_preserves_paragraphs_and_encoding_without_treating_scripts_as_evidence(tmp_path):
    from acquire_nas import main

    identity = '73cd4052-115d-11e3-83d5-0050568939ad'
    row = catalogue_row(identity, '2005-04-04', 'Synthetic public policy speech')
    row.update(pdf_urls=[], html_urls=[f'https://www.nas.gov.sg/archivesonline/data/pdfdoc/{identity}.htm'])
    catalogue = tmp_path / 'catalogue.json'
    catalogue.write_text(json.dumps([row]))
    manifest = tmp_path / 'manifest.json'
    manifest.write_text('{"sources":[]}')
    raw = ('<html><head><meta charset="windows-1252"><script>stealEverything()</script></head><body>'
           '<p>SYNTHETIC SPEECH BY LEE KUAN YEW ON 4 APRIL 2005</p>'
           '<p>The school’s teachers &amp; students discuss public service. This paragraph is a synthetic test, '
           'not a historical quotation. The fixture preserves the words and paragraph boundaries, and keeps '
           'the archive source identity for later review of language and attribution.</p></body></html>').encode('cp1252')
    cache = tmp_path / 'private'
    report = main(['--catalogue', str(catalogue), '--manifest', str(manifest), '--cache', str(cache),
                   '--report', str(tmp_path / 'report.json'), '--html-only', '--delay', '0'],
                  transport=httpx.MockTransport(lambda request: httpx.Response(200, content=raw)))
    result = report['records'][0]
    assert result['status'] == 'extracted-awaiting-review' and result['approved_for_serving'] is False
    assert result['html_sha256'] == hashlib.sha256(raw).hexdigest()
    assert result['encoding_used'] == 'windows-1252'
    paragraphs = json.loads((cache / 'html' / f'{identity}-paragraphs.json').read_text())
    assert len(paragraphs) == 2 and 'school’s teachers & students' in paragraphs[1]
    assert 'stealEverything' not in ''.join(paragraphs)
    assert result['observed_header_dates'] == ['2005-04-04']


def test_short_wrong_date_sources_keep_the_date_conflict_visible_for_both_formats(tmp_path):
    from acquire_nas import main

    identity = '73cd4052-115d-11e3-83d5-0050568939ad'
    for attachment in ['pdf', 'html']:
        row = catalogue_row(identity, '2001-09-10', 'Synthetic dated speech')
        if attachment == 'html':
            row.update(pdf_urls=[], html_urls=['https://www.nas.gov.sg/archivesonline/data/pdfdoc/fixture.htm'])
        directory = tmp_path / attachment
        directory.mkdir()
        catalogue = directory / 'catalogue.json'
        catalogue.write_text(json.dumps([row]))
        manifest = directory / 'manifest.json'
        manifest.write_text('{"sources":[]}')
        cache = directory / 'private'
        if attachment == 'pdf':
            pdfs = cache / 'pdfs'
            pdfs.mkdir(parents=True)
            # Pinned short extraction from a real synthetic PDF, not fabricated archive text.
            writer = PdfWriter()
            page = writer.add_blank_page(width=600, height=800)
            font = DictionaryObject({NameObject('/Type'): NameObject('/Font'), NameObject('/Subtype'): NameObject('/Type1'),
                                     NameObject('/BaseFont'): NameObject('/Helvetica')})
            page[NameObject('/Resources')] = DictionaryObject({NameObject('/Font'): DictionaryObject({NameObject('/F1'): font})})
            stream = DecodedStreamObject()
            stream.set_data(b'BT /F1 12 Tf 50 700 Td (LEE KUAN YEW ON 6 SEPTEMBER 2001) Tj ET')
            page[NameObject('/Contents')] = writer._add_object(stream)
            output = io.BytesIO()
            writer.write(output)
            raw = output.getvalue()
        else:
            raw = b'<html><p>LEE KUAN YEW ON 6 SEPTEMBER 2001</p></html>'
        args = ['--catalogue', str(catalogue), '--manifest', str(manifest), '--cache', str(cache),
                '--report', str(directory / 'report.json'), '--delay', '0']
        if attachment == 'html':
            args.append('--html-only')
        result = main(args, transport=httpx.MockTransport(lambda request: httpx.Response(200, content=raw)))
        record = result['records'][0]
        assert record['extracted_characters'] < 250
        assert record['status'] == 'attachment-date-conflict-review-required'
        assert record['approved_for_serving'] is False

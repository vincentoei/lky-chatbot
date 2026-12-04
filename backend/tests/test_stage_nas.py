"""Offline corpus-artifact boundary; all source text is synthetic."""
import hashlib
import json


def write_review(tmp_path):
    cache = tmp_path / "private"
    pdfs = cache / "pdfs"
    pdfs.mkdir(parents=True)
    identity = "73cd4052-115d-11e3-83d5-0050568939ad"
    pdf = b"%PDF synthetic fixture, not an archival document"
    pages = ["HEADER\nQ: Should this be certain?\nA: Only if", "FOOTER\nthe condition holds.\nEND"]
    raw_pages = json.dumps(pages).encode()
    (pdfs / f"{identity}.pdf").write_bytes(pdf)
    (pdfs / f"{identity}-pages.json").write_bytes(raw_pages)
    ledger = tmp_path / "ledger.json"
    ledger.write_text(json.dumps([{
        "record_id": identity, "recommendation": "recommend", "title": "Synthetic conditional interview",
        "event_date": "1967-04-11", "publication_date": None,
        "record_url": f"https://www.nas.gov.sg/archivesonline/speeches/record-details/{identity}",
        "source_type": "interview-transcript", "pdf_sha256": hashlib.sha256(pdf).hexdigest(),
        "pdf_pages": 2, "permission_status": "unresolved", "approved_for_serving": False,
    }]))
    plan = tmp_path / "plan.json"
    plan.write_text(json.dumps({"access_date": "2026-12-04", "sources": [{
        "record_id": identity, "pages_sha256": hashlib.sha256(raw_pages).hexdigest(),
        "author": "Synthetic archive recorder", "speaker": "Fixture interviewer and respondent",
        "selections": [{"id": "conditional-answer", "speaker": "Fixture interviewer and respondent",
                        "context": "Synthetic Q/A; retain the question and conditional answer.",
                        "topics": ["geopolitics"], "review_notes": "Entire exchange; page boundary continues answer.",
                        "parts": [{"page": 1, "start": 7, "end": len(pages[0])},
                                  {"page": 2, "start": 7, "end": 27}]}],
    }]}))
    return cache, ledger, plan


def test_staged_corpus_preserves_cross_page_turns_and_cannot_be_indexed(tmp_path):
    from stage_nas import main
    from prepare import main as prepare
    import httpx
    import pytest

    cache, ledger, plan = write_review(tmp_path)
    report_path = tmp_path / "report.json"
    main(["--cache", str(cache), "--ledger", str(ledger), "--plan", str(plan), "--report", str(report_path)])
    staged = cache / "staged"
    manifest = json.loads((staged / "manifest.json").read_text())
    source = manifest["sources"][0]
    blocks = json.loads((staged / source["file"]).read_text())
    assert blocks == [{"text": "Q: Should this be certain? A: Only if the condition holds.",
                       "locator": "PDF pp. 1–2", "speaker": "Fixture interviewer and respondent",
                       "context": "Synthetic Q/A; retain the question and conditional answer."}]
    assert source["event_date"] == "1967-04-11"
    assert source["publication_date"] is None
    assert source["review_status"] == "selected-passages-reviewed; clearance-pending"
    assert source["permitted_use"]["ingestion"] is False
    report = json.loads(report_path.read_text())
    assert report["sources_staged"] == 1
    assert report["passages_staged"] == 1
    assert report["sources_approved_for_serving"] == 0
    assert "Q: Should" not in report_path.read_text()

    def no_provider(request):
        raise AssertionError("Uncleared NAS text must not reach an embedding provider")

    with pytest.raises(ValueError, match="permission required"):
        prepare(["--manifest", str(staged / "manifest.json"), "--output", str(tmp_path / "rejected.json"),
                 "--cache", str(tmp_path / "embedding-cache.json")], transport=httpx.MockTransport(no_provider))
    assert not (tmp_path / "rejected.json").exists()


def test_owner_reported_permission_is_explicit_and_limited_to_the_identified_batch(tmp_path):
    from stage_nas import main
    import pytest

    cache, ledger, plan = write_review(tmp_path)
    permission = tmp_path / "permission.json"
    evidence = {"record_ids": ["73cd4052-115d-11e3-83d5-0050568939ad"],
                "ingestion": True, "display": True, "redistribution": True,
                "status": "NAS permission reported by owner; written terms not inspected",
                "basis_url": "https://example.org/owner-attestation", "evidence_type": "owner-attestation"}
    permission.write_text(json.dumps(evidence))
    args = ["--cache", str(cache), "--ledger", str(ledger), "--plan", str(plan), "--permission", str(permission)]
    report = main(args)
    assert report["permission_evidence_type"] == "owner-attestation"
    assert report["sources_approved_for_serving"] == 1
    source = json.loads((cache / "staged/manifest.json").read_text())["sources"][0]
    assert source["review_status"] == "reviewed"
    assert source["permitted_use"]["status"] == evidence["status"]
    before = (cache / "staged/manifest.json").read_bytes()
    evidence["record_ids"] = []
    permission.write_text(json.dumps(evidence))
    with pytest.raises(ValueError, match="exactly this source batch"):
        main(args)
    assert (cache / "staged/manifest.json").read_bytes() == before


def test_staging_rejects_overlapping_spans_without_publishing_partial_text(tmp_path):
    from stage_nas import main
    import pytest

    cache, ledger, plan = write_review(tmp_path)
    data = json.loads(plan.read_text())
    data["sources"][0]["selections"][0]["parts"] = [
        {"page": 1, "start": 7, "end": 20}, {"page": 1, "start": 15, "end": 30}]
    plan.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="overlap"):
        main(["--cache", str(cache), "--ledger", str(ledger), "--plan", str(plan)])
    assert not (cache / "staged").exists()


def test_reproduction_merges_the_batch_without_losing_existing_sources(tmp_path):
    from stage_nas import main
    from tests.test_prepare import write_manifest

    cache, ledger, plan = write_review(tmp_path)
    output = tmp_path / "corpus"
    output.mkdir()
    manifest = write_manifest(output)
    original = json.loads(manifest.read_text())["sources"][0]
    original_bytes = (output / original["file"]).read_bytes()
    args = ["--cache", str(cache), "--ledger", str(ledger), "--plan", str(plan),
            "--output", str(output), "--merge"]
    main(args)
    first = manifest.read_bytes()
    sources = json.loads(first)["sources"]
    assert len(sources) == 2
    assert sources[0] == original
    assert (output / original["file"]).read_bytes() == original_bytes
    main(args)
    assert manifest.read_bytes() == first


def test_html_selections_retain_paragraph_locators_and_reject_changed_original_bytes(tmp_path):
    from stage_nas import main
    import pytest

    cache, ledger, plan = write_review(tmp_path)
    identity = '73cd4052-115d-11e3-83d5-0050568939ad'
    html = cache / 'html'
    html.mkdir()
    original = b'<html><p>Fixture heading</p><div>Only if the condition holds.</div></html>'
    (html / f'{identity}.html').write_bytes(original)
    paragraphs = json.dumps(['Fixture heading', 'Only if the condition holds.']).encode()
    (html / f'{identity}-paragraphs.json').write_bytes(paragraphs)
    rows = json.loads(ledger.read_text())
    rows[0].update(html_sha256=hashlib.sha256(original).hexdigest(), html_paragraphs=2)
    ledger.write_text(json.dumps(rows))
    review = json.loads(plan.read_text())
    source = review['sources'][0]
    source.pop('pages_sha256')
    source.update(source_format='html', paragraphs_sha256=hashlib.sha256(paragraphs).hexdigest())
    source['selections'][0]['parts'] = [{'paragraph': 2, 'start': 0, 'end': 28}]
    plan.write_text(json.dumps(review))
    args = ['--cache', str(cache), '--ledger', str(ledger), '--plan', str(plan)]
    main(args)
    staged = cache / 'staged'
    manifest = staged / 'manifest.json'
    entry = json.loads(manifest.read_text())['sources'][0]
    block = json.loads((staged / entry['file']).read_text())[0]
    assert block['text'] == 'Only if the condition holds.'
    assert block['locator'] == 'HTML paragraph 2'
    assert 'HTML SHA256' in entry['extraction_method']
    before = manifest.read_bytes()
    (html / f'{identity}.html').write_bytes(original + b'changed')
    with pytest.raises(ValueError, match='pinned HTML/text changed'):
        main(args)
    assert manifest.read_bytes() == before


def test_restaging_existing_source_preserves_manifest_order_for_exact_rebuilds(tmp_path):
    from stage_nas import main
    from tests.test_prepare import write_manifest

    cache, ledger, plan = write_review(tmp_path)
    output = tmp_path / 'corpus'
    output.mkdir()
    manifest = write_manifest(output)
    args = ['--cache', str(cache), '--ledger', str(ledger), '--plan', str(plan),
            '--output', str(output), '--merge']
    main(args)
    data = json.loads(manifest.read_text())
    first = data['sources'][0]
    later = {**first, 'id': 'later-source', 'file': 'later.json'}
    (output / later['file']).write_bytes((output / first['file']).read_bytes())
    data['sources'].append(later)
    manifest.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n')
    before = manifest.read_bytes()
    main(args)
    assert manifest.read_bytes() == before

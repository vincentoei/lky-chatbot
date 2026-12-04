"""Offline catalogue artifacts: synthetic metadata, no source acquisition."""
import csv
import json


def test_catalogue_preserves_dates_groups_formats_and_excludes_non_speakers(tmp_path):
    from catalogue_nas import main

    source = tmp_path / "page.json"
    source.write_text(json.dumps({"ok": True, "items": [{
        "url": "https://www.nas.gov.sg/archivesonline/speeches/search-result?test=synthetic",
        "text": """1 - 2 of 1989 items

[Synthetic interview on 1 September](https://www.nas.gov.sg/archivesonline/speeches/record-details/synthetic-one)

Lee, Kuan Yew | 01/09/2010

Synthetic test agency

[PDF](https://www.nas.gov.sg/archivesonline/data/pdfdoc/20100920006/interview.pdf)
[HTML](https://www.nas.gov.sg/archivesonline/data/pdfdoc/20100920006.htm)

* * *

[Synthetic announcement about Lee Kuan Yew](https://www.nas.gov.sg/archivesonline/speeches/record-details/synthetic-two)

09/04/2015

Synthetic test agency

[PDF](https://www.nas.gov.sg/archivesonline/data/pdfdoc/20150416003/announcement.pdf)
"""}]}))
    output = tmp_path / "catalogue"
    main(["--input", str(source), "--output", str(output)])
    with (output / "catalogue.csv").open() as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == 2
    assert rows[0]["event_date"] == "2010-09-01"
    assert rows[0]["publication_date"] == ""
    assert rows[0]["document_number_hint"] == "20100920006"
    assert rows[0]["eligible_for_review"] == "True"
    assert rows[0]["review_status"] == "metadata-only"
    assert rows[0]["permission_status"] == "unresolved"
    assert rows[1]["eligible_for_review"] == "False"
    assert rows[1]["speaker"] == ""
    report = json.loads((output / "summary.json").read_text())
    assert report["distinct_records"] == 2
    assert report["eligible_for_review"] == 1
    assert report["observed_total"] == 1989
    assert report["coverage"] == "partial"
    assert report["sources_approved_for_serving"] == 0


def test_repeated_records_merge_formats_before_deciding_review_eligibility(tmp_path):
    from catalogue_nas import main

    inputs = []
    for number, links in enumerate(("", "[PDF](https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999122802/synthetic.pdf)")):
        path = tmp_path / f"page-{number}.json"
        path.write_text(json.dumps({"ok": True, "items": [{
            "url": f"https://www.nas.gov.sg/archivesonline/speeches/search-result?synthetic={number}",
            "text": "1 - 1 of 1 items\n\n"
                    "[=Synthetic title](https://www.nas.gov.sg/archivesonline/speeches/record-details/synthetic-one)\n\n"
                    "Lee, Kuan Yew | 28/12/1999\n\nSynthetic agency\n\n" + links}]}))
        inputs.extend(["--input", str(path)])
    output = tmp_path / "out"
    report = main([*inputs, "--output", str(output)])
    rows = json.loads((output / "catalogue.json").read_text())
    assert len(rows) == 1
    assert rows[0]["eligible_for_review"] is True
    assert rows[0]["document_number_hint"] == "1999122802"
    assert len(rows[0]["source_pages"]) == 2
    assert rows[0]["pdf_urls"] == ["https://www.nas.gov.sg/archivesonline/data/pdfdoc/1999122802/synthetic.pdf"]
    assert report["repeated_record_appearances"] == 1
    assert report["coverage"] == "partial"
    with (output / "catalogue.csv").open() as file:
        csv_row = next(csv.DictReader(file))
    assert csv_row["title"] == "'=Synthetic title"


def test_structured_exports_preserve_missing_partial_and_ranged_dates_for_review(tmp_path):
    from catalogue_nas import main

    records = []
    for number, raw_date in enumerate(("", "04/1967", "1967–1968"), 1):
        records.append({"title": f"Synthetic metadata {number}", "speaker": "Lee, Kuan Yew",
                        "covering_date": raw_date, "agency": "Synthetic agency",
                        "record_url": f"https://www.nas.gov.sg/archivesonline/speeches/record-details/synthetic-{number}",
                        "pdf_urls": [f"https://www.nas.gov.sg/archivesonline/data/pdfdoc/test-{number}.pdf"],
                        "html_urls": []})
    page = tmp_path / "structured.json"
    page.write_text(json.dumps({"ok": True, "schema_version": 2, "items": [{
        "url": "https://www.nas.gov.sg/archivesonline/speeches/search-result?synthetic=1",
        "range": {"start": 1, "end": 3, "total": 3}, "records": records}]}))
    output = tmp_path / "out"
    report = main(["--input", str(page), "--output", str(output)])
    rows = json.loads((output / "catalogue.json").read_text())
    assert [row["event_date"] for row in rows] == ["", "1967-04", ""]
    assert [row["event_date_raw"] for row in rows] == ["", "04/1967", "1967–1968"]
    assert [row["metadata_flags"] for row in rows] == [
        ["missing-covering-date"], ["partial-covering-date"], ["unparsed-covering-date"]]
    assert all(row["publication_date"] == "" and row["permission_status"] == "unresolved" for row in rows)
    assert report["records_with_metadata_flags"] == 3


def test_matching_titles_speakers_and_dates_flag_duplicate_candidates_without_dropping_rows(tmp_path):
    from catalogue_nas import main

    records = []
    for number, title in enumerate(("Synthetic INTERVIEW Part I", "Synthetic interview — Part I"), 1):
        records.append({"title": title, "speaker": "Lee, Kuan Yew", "covering_date": "18/12/1999",
                        "agency": "Synthetic agency",
                        "record_url": f"https://www.nas.gov.sg/archivesonline/speeches/record-details/synthetic-{number}",
                        "pdf_urls": [f"https://www.nas.gov.sg/archivesonline/data/pdfdoc/different-{number}.pdf"]})
    source = tmp_path / "page.json"
    source.write_text(json.dumps({"ok": True, "items": [{
        "url": "https://www.nas.gov.sg/archivesonline/speeches/search-result?synthetic=1",
        "range": {"start": 1, "end": 2, "total": 2}, "records": records}]}))
    output = tmp_path / "out"
    main(["--input", str(source), "--output", str(output)])
    rows = json.loads((output / "catalogue.json").read_text())
    assert len(rows) == 2
    assert rows[0]["duplicate_candidate_ids"] == ["synthetic-2"]
    assert rows[0]["duplicate_reasons"] == {"synthetic-2": ["same-title-speaker-date"]}
    assert rows[1]["duplicate_candidate_ids"] == ["synthetic-1"]


def test_sparse_records_keep_supplied_ids_across_pages_without_inventing_links(tmp_path):
    from catalogue_nas import main

    first = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
    second = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
    pages = []
    for page_number, identity in [(1, first), (2, first), (1, second)]:
        pages.append({"url": f"https://www.nas.gov.sg/archivesonline/speeches/search-result?page-num={page_number}",
                      "range": {"start": page_number, "end": page_number, "total": 3},
                      "records": [{"record_id": identity, "title": "", "speaker": "Lee, Kuan Yew",
                                   "covering_date": "01/01/1967", "agency": "Synthetic agency",
                                   "record_url": "", "pdf_urls": [], "html_urls": []}]})
    source = tmp_path / "sparse.json"
    source.write_text(json.dumps({"ok": True, "schema_version": 2, "items": pages}))
    output = tmp_path / "out"
    report = main(["--input", str(source), "--output", str(output)])
    rows = json.loads((output / "catalogue.json").read_text())
    assert [row["record_id"] for row in rows] == [first, second]
    assert len(rows[0]["source_pages"]) == 2
    assert all(row["record_url"] == "" and not row["eligible_for_review"] for row in rows)
    assert all("missing-or-invalid-record-url" in row["metadata_flags"] for row in rows)
    assert all(row["record_id_basis"] == "supplied-checkbox-id" for row in rows)
    assert report["repeated_record_appearances"] == 1

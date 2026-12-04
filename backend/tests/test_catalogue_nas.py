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

"""Reviewed FRUS selections for issue #4; invoked by acquire_frus.py --expanded."""
import json
from pathlib import Path
from urllib.request import urlopen
import xml.etree.ElementTree as ET

from acquire_frus import NS, REVISION, without_notes
from corpus import digest

# Inclusive positions among the document's direct TEI p children, before removing
# headers/notes. These are stable locators only for the pinned, hash-checked XML.
VOLUMES = {
    "frus1969-76ve12": "13f693e167e60cb0b84ab8df55830bdc66d5c911957a533f0d9b4fa2e3addce1",
    "frus1977-80v22": "7755c32f03fab934517d74dedac305b4170796d803a2606c37f713acb4e026a4",
}
SELECTIONS = [
    ("frus1969-76ve12", "d293", "1973-04-10", "2011-03-03", 25, [(3, 25)],
     "Lee Kuan Yew’s meeting with Richard Nixon",
     "Henry A. Kissinger (memorandum for the President's files); U.S. Department of State (publisher)",
     "Lee Kuan Yew and Richard Nixon, as recorded in a U.S. memorandum"),
    ("frus1969-76ve12", "d298", "1975-05-08", "2011-03-03", 166, [(44, 58), (138, 145)],
     "Lee Kuan Yew’s meeting with Henry Kissinger (selected exchanges)",
     "Jerry Bremer (notetaker); U.S. Department of State (publisher)",
     "Lee Kuan Yew and Henry Kissinger, as recorded by a U.S. notetaker"),
    ("frus1977-80v22", "d199", "1977-10-07", "2017", 12, [(1, 12)],
     "Lee Kuan Yew’s meeting with Jimmy Carter",
     "U.S. government memorandum (individual drafter not identified in source note); U.S. Department of State (publisher)",
     "Lee Kuan Yew, Jimmy Carter and other participants, as reported in a U.S. memorandum"),
    ("frus1977-80v22", "d209", "1978-10-02", "2017", 9, [(1, 9)],
     "Lee Kuan Yew’s meeting with Walter Mondale",
     "Robert Oakley (drafter, 5 October 1978); U.S. Department of State (publisher)",
     "Lee Kuan Yew, Walter Mondale and Jimmy Carter, as reported by Robert Oakley"),
]


def expand(cache: Path, output: Path) -> None:
    roots = {}
    for volume, expected in VOLUMES.items():
        path = cache / f"{volume}.xml"
        if not path.exists():
            with urlopen(f"https://raw.githubusercontent.com/HistoryAtState/frus/{REVISION}/volumes/{volume}.xml", timeout=30) as response:
                path.write_bytes(response.read())
        raw = path.read_bytes()
        if digest(raw) != expected:
            raise ValueError(f"{volume}: changed XML requires renewed review")
        roots[volume] = ET.fromstring(raw)
    manifest = json.loads((output / "manifest.json").read_text())
    for volume, identity, date, published, count, ranges, title, author, speaker in SELECTIONS:
        document = roots[volume].find(f'.//t:div[@xml:id="{identity}"]', NS)
        if document is None:
            raise ValueError(f"Reviewed document {identity} missing")
        paragraphs = document.findall("t:p", NS)
        if len(paragraphs) != count:
            raise ValueError(f"{identity}: reviewed paragraph structure changed")
        blocks = []
        for start, end in ranges:
            context = (f"U.S. diplomatic record of the {date} Washington meeting. "
                       f"Selected direct TEI paragraphs {start}–{end}, excluding editorial notes. "
                       "Preserve each participant's attribution and the recorder's perspective; "
                       "this is not an authored speech, interview, or certified verbatim transcript.")
            for position in range(start, end + 1):
                blocks.append({"text": without_notes(paragraphs[position - 1]),
                               "locator": f"Document {identity[1:]}, direct TEI paragraph {position}",
                               "speaker": speaker, "context": context})
        raw = (json.dumps(blocks, ensure_ascii=False, indent=2) + "\n").encode()
        filename = f"{volume}-{identity}.json"
        (output / filename).write_bytes(raw)
        manifest["sources"].append({
            "id": f"{volume}-{identity}", "title": f"Memorandum of Conversation: {title}",
            "url": f"https://history.state.gov/historicaldocuments/{volume}/{identity}",
            "author": author, "speaker": speaker, "type": "diplomatic-memorandum",
            "event_date": date, "publication_date": published, "access_date": "2026-12-04",
            "locators": "; ".join(f"Document {identity[1:]}, direct TEI paragraphs {a}–{b}" for a, b in ranges),
            "extraction_method": f"ElementTree from official TEI XML revision {REVISION}; see acquire_topics.py. "
                                 "Direct paragraph positions include headers; notes excluded with tails retained. "
                                 "Publication date is volume release (2011) or imprint year (2017), not migration.",
            "content_hash": digest(raw), "review_status": "reviewed",
            "permitted_use": {"ingestion": True, "display": True, "redistribution": True, "status": "CC0",
                              "basis_url": f"https://github.com/HistoryAtState/frus/blob/{REVISION}/LICENSE.md"},
            "file": filename,
        })
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"sources": len(manifest["sources"]), "volumes": VOLUMES}))

"""Reviewed FRUS selections for issue #4; invoked by acquire_frus.py --expanded."""
import json
from dataclasses import dataclass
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
@dataclass(frozen=True, kw_only=True)
class ReviewedSelection:
    volume: str
    document_id: str
    event_date: str
    publication_date: str
    paragraph_count: int
    ranges: tuple[tuple[int, int], ...]
    title: str
    author: str
    speaker: str


SELECTIONS = [
    ReviewedSelection(volume="frus1969-76ve12", document_id="d293", event_date="1973-04-10",
                      publication_date="2011-03-03", paragraph_count=25, ranges=((3, 25),),
                      title="Lee Kuan Yew’s meeting with Richard Nixon",
                      author="Henry A. Kissinger (memorandum for the President's files); U.S. Department of State (publisher)",
                      speaker="Lee Kuan Yew and Richard Nixon, as recorded in a U.S. memorandum"),
    ReviewedSelection(volume="frus1969-76ve12", document_id="d298", event_date="1975-05-08",
                      publication_date="2011-03-03", paragraph_count=166, ranges=((44, 58), (138, 145)),
                      title="Lee Kuan Yew’s meeting with Henry Kissinger (selected exchanges)",
                      author="Jerry Bremer (notetaker); U.S. Department of State (publisher)",
                      speaker="Lee Kuan Yew and Henry Kissinger, as recorded by a U.S. notetaker"),
    ReviewedSelection(volume="frus1977-80v22", document_id="d199", event_date="1977-10-07",
                      publication_date="2017", paragraph_count=12, ranges=((1, 12),),
                      title="Lee Kuan Yew’s meeting with Jimmy Carter",
                      author="U.S. government memorandum (individual drafter not identified in source note); U.S. Department of State (publisher)",
                      speaker="Lee Kuan Yew, Jimmy Carter and other participants, as reported in a U.S. memorandum"),
    ReviewedSelection(volume="frus1977-80v22", document_id="d209", event_date="1978-10-02",
                      publication_date="2017", paragraph_count=9, ranges=((1, 9),),
                      title="Lee Kuan Yew’s meeting with Walter Mondale",
                      author="Robert Oakley (drafter, 5 October 1978); U.S. Department of State (publisher)",
                      speaker="Lee Kuan Yew, Walter Mondale and Jimmy Carter, as reported by Robert Oakley"),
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
    for selection in SELECTIONS:
        volume, identity = selection.volume, selection.document_id
        document = roots[volume].find(f'.//t:div[@xml:id="{identity}"]', NS)
        if document is None:
            raise ValueError(f"Reviewed document {identity} missing")
        paragraphs = document.findall("t:p", NS)
        if len(paragraphs) != selection.paragraph_count:
            raise ValueError(f"{identity}: reviewed paragraph structure changed")
        blocks = []
        for start, end in selection.ranges:
            context = (f"U.S. diplomatic record of the {selection.event_date} Washington meeting. "
                       f"Selected direct TEI paragraphs {start}–{end}, excluding editorial notes. "
                       "Preserve each participant's attribution and the recorder's perspective; "
                       "this is not an authored speech, interview, or certified verbatim transcript.")
            for position in range(start, end + 1):
                blocks.append({"text": without_notes(paragraphs[position - 1]),
                               "locator": f"Document {identity[1:]}, direct TEI paragraph {position}",
                               "speaker": selection.speaker, "context": context})
        raw = (json.dumps(blocks, ensure_ascii=False, indent=2) + "\n").encode()
        filename = f"{volume}-{identity}.json"
        (output / filename).write_bytes(raw)
        manifest["sources"].append({
            "id": f"{volume}-{identity}", "title": f"Memorandum of Conversation: {selection.title}",
            "url": f"https://history.state.gov/historicaldocuments/{volume}/{identity}",
            "author": selection.author, "speaker": selection.speaker, "type": "diplomatic-memorandum",
            "event_date": selection.event_date, "publication_date": selection.publication_date, "access_date": "2026-12-04",
            "locators": "; ".join(f"Document {identity[1:]}, direct TEI paragraphs {a}–{b}" for a, b in selection.ranges),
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

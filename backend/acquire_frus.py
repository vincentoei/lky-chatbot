"""Reproduce the reviewed CC0 seed from the official, pinned FRUS TEI XML."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen
import xml.etree.ElementTree as ET

REVISION = "07d3b195e27c6ccf52bf142383cc46780fb00764"
UPSTREAM = f"https://raw.githubusercontent.com/HistoryAtState/frus/{REVISION}/volumes/frus1964-68v26.xml"
NS = {"t": "http://www.tei-c.org/ns/1.0", "xml": "http://www.w3.org/XML/1998/namespace"}


def without_notes(element: ET.Element) -> str:
    """Remove editorial notes while preserving inline text and note tails."""
    for parent in element.iter():
        for child in list(parent):
            if child.tag == "{" + NS["t"] + "}note":
                position = list(parent).index(child)
                tail = child.tail or ""
                if position:
                    previous = list(parent)[position - 1]
                    previous.tail = (previous.tail or "") + tail
                else:
                    parent.text = (parent.text or "") + tail
                parent.remove(child)
    return " ".join("".join(element.itertext()).split())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xml", type=Path, default=Path(".cache/frus1964-68v26.xml"))
    parser.add_argument("--output", type=Path, default=Path("corpus"))
    parser.add_argument("--expanded", action="store_true", help="Include the four additional reviewed government records")
    args = parser.parse_args()
    if not args.xml.exists():
        args.xml.parent.mkdir(parents=True, exist_ok=True)
        with urlopen(UPSTREAM, timeout=30) as response:
            args.xml.write_bytes(response.read())
    raw = args.xml.read_bytes()
    expected = "ee4cb0611d82084fb0609728b9862a3e2e173c99926c4880983ecc607bf19728"
    if hashlib.sha256(raw).hexdigest() != expected:
        raise SystemExit("Upstream XML hash changed; requires renewed source review")
    document = ET.fromstring(raw).find('.//t:div[@xml:id="d285"]', NS)
    if document is None:
        raise SystemExit("Reviewed document d285 missing")
    items = [
        item for listing in document.findall("t:list", NS) if not listing.get("type")
        for item in listing.findall("t:item", NS)
    ]
    if len(items) != 4:
        raise SystemExit("Reviewed section structure changed")
    blocks = []
    for number, item in enumerate(items, 1):
        # Editorial notes contain different dates/conversations; never blend them into the meeting.
        text = without_notes(item)
        blocks.append({"text": text, "locator": f"Document 285, section {number}, pp. 634–635",
                       "speaker": "Lee Kuan Yew and Dean Rusk, as reported by Francis J. Galbraith",
                       "context": "U.S. diplomatic memorandum of the 17 October 1967 meeting at Blair House. "
                                  "Reported speech, not a verbatim transcript. Includes Rusk’s questions/replies "
                                  "and the drafter’s characterizations; preserve those distinctions."})
    args.output.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(blocks, ensure_ascii=False, indent=2) + "\n").encode()
    (args.output / "frus-d285.json").write_bytes(data)
    source = {
        "id": "frus1964-68v26-d285", "title": "Memorandum of Conversation: Lee Kuan Yew’s Meeting with Dean Rusk",
        "url": "https://history.state.gov/historicaldocuments/frus1964-68v26/d285",
        "author": "Francis J. Galbraith (drafter); U.S. Department of State (publisher)",
        "speaker": "Lee Kuan Yew and Dean Rusk (reported by Galbraith)",
        "type": "diplomatic-memorandum", "event_date": "1967-10-17", "publication_date": "2001-08-08",
        "access_date": "2026-12-04", "locators": "FRUS 1964–1968, Volume XXVI, Document 285, pp. 634–635, sections 1–4",
        "extraction_method": f"ElementTree from official TEI XML revision {REVISION}; d285 numbered list items; "
                             "editorial notes excluded; whitespace normalized. See acquire_frus.py and corpus/README.md.",
        "content_hash": hashlib.sha256(data).hexdigest(), "review_status": "reviewed",
        "permitted_use": {"ingestion": True, "display": True, "redistribution": True, "status": "CC0",
                          "basis_url": f"https://github.com/HistoryAtState/frus/blob/{REVISION}/LICENSE.md"},
        "file": "frus-d285.json",
    }
    (args.output / "manifest.json").write_text(json.dumps({"sources": [source]}, ensure_ascii=False, indent=2) + "\n")
    if args.expanded:
        from acquire_topics import expand
        expand(args.xml.parent, args.output)
    print(json.dumps({"source": source["id"], "sections": len(blocks), "upstream_url": UPSTREAM,
                      "upstream_sha256": expected, "content_hash": source["content_hash"]}))


if __name__ == "__main__":
    main()

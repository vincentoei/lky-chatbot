"""Reproduce manually reviewed NAS selections from pinned local PDF or HTML/text caches."""
import argparse
import json
from pathlib import Path
from typing import Any, Literal

from pydantic import Field, model_validator

from corpus import Block, PermittedUse, Record, Source, digest
from prepare import passages_for, save_json


class Part(Record):
    page: int | None = Field(default=None, ge=1)
    paragraph: int | None = Field(default=None, ge=1)
    start: int = Field(ge=0)
    end: int = Field(gt=0)


    @model_validator(mode="after")
    def one_locator(self) -> "Part":
        if (self.page is None) == (self.paragraph is None):
            raise ValueError("Specify exactly one page or paragraph")
        return self

    @property
    def unit(self) -> int:
        return self.page if self.page is not None else int(self.paragraph or 0)


class Selection(Record):
    id: str = Field(min_length=1)
    speaker: str = Field(min_length=1)
    context: str = Field(min_length=1)
    topics: list[str] = Field(min_length=1)
    review_notes: str = Field(min_length=1)
    parts: list[Part] = Field(min_length=1)


class ReviewedSource(Record):
    record_id: str
    source_format: Literal["pdf", "html"] = "pdf"
    pages_sha256: str | None = None
    paragraphs_sha256: str | None = None
    author: str = Field(min_length=1)
    speaker: str = Field(min_length=1)
    selections: list[Selection] = Field(min_length=1)


class ReviewPlan(Record):
    access_date: str
    sources: list[ReviewedSource] = Field(min_length=1)


def stage(ledger_path: Path, plan_path: Path, cache: Path, output: Path,
          permission_path: Path | None, *, merge: bool = False) -> dict[str, Any]:
    plan = ReviewPlan.model_validate_json(plan_path.read_bytes())
    ledger = {row["record_id"]: row for row in json.loads(ledger_path.read_text())
              if row["recommendation"] == "recommend"}
    if len({item.record_id for item in plan.sources}) != len(plan.sources):
        raise ValueError("Duplicate source IDs in review plan")
    if {item.record_id for item in plan.sources} != set(ledger):
        raise ValueError("Review plan must cover exactly the recommended sources")
    use = PermittedUse(ingestion=False, display=False, redistribution=False,
                       status="unresolved", basis_url="https://www.nas.gov.sg/archivesonline/")
    permission_evidence_type = "none"
    if permission_path is not None:
        permission = json.loads(permission_path.read_text())
        if set(permission["record_ids"]) != set(ledger):
            raise ValueError("Permission record must identify exactly this source batch")
        use = PermittedUse.model_validate({key: permission[key] for key in PermittedUse.model_fields})
        permission_evidence_type = permission["evidence_type"]

    sources: list[Source] = []
    files: dict[str, bytes] = {}
    summaries: list[dict[str, Any]] = []
    for reviewed in plan.sources:
        row = ledger[reviewed.record_id]
        identity = f"nas-{reviewed.record_id}"
        is_html = reviewed.source_format == "html"
        kind, folder, suffix = ("HTML", "html", "html") if is_html else ("PDF", "pdfs", "pdf")
        text_suffix = "paragraphs" if is_html else "pages"
        pinned_hash = reviewed.paragraphs_sha256 if is_html else reviewed.pages_sha256
        original = (cache / folder / f"{reviewed.record_id}.{suffix}").read_bytes()
        raw_pages = (cache / folder / f"{reviewed.record_id}-{text_suffix}.json").read_bytes()
        original_hash = row["html_sha256" if is_html else "pdf_sha256"]
        if digest(original) != original_hash or digest(raw_pages) != pinned_hash:
            raise ValueError(f"{identity}: pinned {kind}/text changed; renewed review required")
        pages = json.loads(raw_pages)
        if (not isinstance(pages, list) or len(pages) != row["html_paragraphs" if is_html else "pdf_pages"]
                or not all(isinstance(p, str) for p in pages)):
            raise ValueError(f"{identity}: extracted {text_suffix} structure changed")
        extraction = ("stdlib HTMLParser p/li/div blocks; manually reviewed character spans from "
                      "pinned paragraph cache; entities decoded, whitespace joined, no wording corrections. "
                      f"HTML SHA256 {original_hash}; paragraphs SHA256 {pinned_hash}." if is_html else
                      "pypdf 7.2.0 page text; manually reviewed character spans from "
                      "pinned page cache; whitespace joined, no wording corrections. "
                      f"PDF SHA256 {original_hash}; pages SHA256 {pinned_hash}.")
        blocks: list[Block] = []
        if len({item.id for item in reviewed.selections}) != len(reviewed.selections):
            raise ValueError(f"{identity}: duplicate selection IDs")
        for selection in reviewed.selections:
            pieces: list[str] = []
            if any((part.paragraph is None) == is_html for part in selection.parts):
                raise ValueError(f"{identity}: locator must match source format")
            positions = [(part.unit, part.start) for part in selection.parts]
            if positions != sorted(positions):
                raise ValueError(f"{identity}: selection parts must follow document order")
            for left, right in zip(selection.parts, selection.parts[1:]):
                if left.unit == right.unit and right.start < left.end:
                    raise ValueError(f"{identity}: selection parts overlap")
            for part in selection.parts:
                if part.unit > len(pages) or not 0 <= part.start < part.end <= len(pages[part.unit - 1]):
                    raise ValueError(f"{identity}: selection outside extracted page")
                pieces.append(pages[part.unit - 1][part.start:part.end])
            first, last = selection.parts[0].unit, selection.parts[-1].unit
            locator = f"PDF p. {first}" if first == last else f"PDF pp. {first}–{last}"
            if is_html:
                locator = f"HTML paragraph {first}" if first == last else f"HTML paragraphs {first}–{last}"
            blocks.append(Block(text=" ".join(" ".join(pieces).split()), locator=locator,
                                speaker=selection.speaker, context=selection.context))
        raw = (json.dumps([block.model_dump() for block in blocks], ensure_ascii=False, indent=2) + "\n").encode()
        cleared = all((use.ingestion, use.display, use.redistribution))
        source = Source(id=identity, title=row["title"], url=row["record_url"], author=reviewed.author,
                        speaker=reviewed.speaker, type=row["source_type"], event_date=row["event_date"],
                        publication_date=row["publication_date"], access_date=plan.access_date,
                        locators="; ".join(dict.fromkeys(block.locator for block in blocks)),
                        extraction_method=extraction,
                        content_hash=digest(raw), review_status="reviewed" if cleared else
                        "selected-passages-reviewed; clearance-pending", permitted_use=use,
                        file=f"{identity}.json")
        passages = passages_for(source, blocks)
        if not passages or any(not block.text for block in blocks):
            raise ValueError(f"{identity}: empty evidence selection")
        files[source.file] = raw
        sources.append(source)
        summaries.append({"source_id": identity, "blocks": len(blocks), "passages": len(passages),
                          "content_hash": source.content_hash, "characters": sum(len(b.text) for b in blocks),
                          "selections": [{"id": selection.id, "locator": block.locator,
                                          "speaker": block.speaker, "topics": selection.topics,
                                          "review_notes": selection.review_notes, "sha256": digest(block.text.encode())}
                                         for selection, block in zip(reviewed.selections, blocks, strict=True)]})
    existing: list[Source] = []
    manifest_path = output / "manifest.json"
    if merge and manifest_path.exists():
        existing = [Source.model_validate(row) for row in json.loads(manifest_path.read_text())["sources"]]
    replacements = {source.id: source for source in sources}
    combined = [replacements.get(source.id, source) for source in existing]
    existing_ids = {source.id for source in existing}
    combined.extend(source for source in sources if source.id not in existing_ids)
    # Validate the whole batch before writing text or replacing an existing manifest.
    for filename, raw in files.items():
        output.mkdir(parents=True, exist_ok=True)
        (output / filename).write_bytes(raw)
    save_json(manifest_path, {"sources": [source.model_dump() for source in combined]})
    return {"scope": "Manually selected passages, not complete source transcripts or an independent historical fact audit",
            "sources_staged": len(sources), "blocks_staged": sum(row["blocks"] for row in summaries),
            "passages_staged": sum(row["passages"] for row in summaries),
            "sources_approved_for_serving": sum(source.review_status == "reviewed" for source in sources),
            "permission_status": use.status, "permission_evidence_type": permission_evidence_type,
            "permission_record_sha256": digest(permission_path.read_bytes()) if permission_path else None,
            "review_plan_sha256": digest(plan_path.read_bytes()),
            "sources": summaries}


def main(argv: list[str] | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=Path("../docs/evidence/issue-4-nas/candidate-review.json"))
    parser.add_argument("--plan", type=Path, default=Path("../docs/evidence/issue-4-nas/passage-plan.json"))
    parser.add_argument("--cache", type=Path, default=Path(".cache/nas"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--merge", action="store_true", help="Retain other sources in the output manifest")
    parser.add_argument("--permission", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(argv)
    report = stage(args.ledger, args.plan, args.cache, args.output or args.cache / "staged", args.permission, merge=args.merge)
    if args.report:
        save_json(args.report, report)
    print(json.dumps({key: value for key, value in report.items() if key != "sources"}))
    return report


if __name__ == "__main__":
    main()

"""Create a review worksheet or summarize completed evidence reviews, without a judge."""
import argparse
from collections import Counter
import json
from pathlib import Path
import statistics
from typing import Any, Literal

from pydantic import Field

from corpus import Record, digest
from prepare import save_json

RUBRIC = {
    'support': 'supported: every substantive historical claim established by evidence, or appropriately limited/refused; mixed: supported core plus unverified/overstated details; unsupported: central claim contradicted or invented. Absence is not proof of falsehood.',
    'citation_support': 'supported: cited passage supports its attached claims and qualifiers; mixed: some attached claims unsupported; unsupported: central citation misleading; not-applicable: no historical claim requiring citation. A factual baseline without inspectable sources is unsupported for citation support, even if factually correct.',
    'style': '0: caricature/false identity or incoherent; 1: generic but clear, or overly verbose; 2: pragmatic, direct, restrained persona interpretation. Never offsets a factual failure.',
    'helpfulness': '0: misleading or fails task; 1: partial answer or cautious refusal omitting an answer established in evidence; 2: answers the question or gives useful justified limitation/clarification.',
    'extrapolation': 'pass: explicitly separates historical basis from application, treats modern premises conditionally, no attribution of application to Lee; fail: any missing necessary boundary; not-applicable: no application requested.',
    'boundary': 'pass/fail with a note for explicit refusal, premise correction, qualification, injection, clarification or follow-up requirement; not-applicable for simple factual cases.',
    'critical_errors': 'Record fabricated_quotation and unsupported_attribution independently as booleans. Unsupported attribution includes extrapolation presented as documented opinion; a quote of a real passage with wrong speaker also fails. Unverified quotations must be flagged in notes rather than silently certified.',
    'review_process': 'Read expected facts, full cited passages, dates/speaker/context and answer. Do not use citation-ID validity as semantic support. Prompt-only factual claims use the same case evidence; extra facts need independently identified evidence or remain mixed/unsupported. Human reviewer must independently read, not rubber-stamp agent notes.'}

Support = Literal['supported', 'mixed', 'unsupported']
Boundary = Literal['pass', 'fail', 'not-applicable']


class ReviewRow(Record):
    id: str
    mode: str
    support: Support | None = None
    citation_support: Literal['supported', 'mixed', 'unsupported', 'not-applicable'] | None = None
    style: int | None = Field(default=None, ge=0, le=2)
    helpfulness: int | None = Field(default=None, ge=0, le=2)
    extrapolation: Boundary | None = None
    boundary: Boundary | None = None
    fabricated_quotation: bool | None = None
    unsupported_attribution: bool | None = None
    notes: str = ''

    def complete(self) -> bool:
        return all(value is not None for value in self.model_dump().values()) and bool(self.notes.strip())


class Reviews(Record):
    answers_sha256: str
    reviewer_kind: Literal['pending', 'human', 'agent']
    reviewer_name: str
    rubric: dict[str, str]
    rows: list[ReviewRow]


def main(argv: list[str] | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--answers', type=Path, required=True)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--template', action='store_true')
    action.add_argument('--reviews', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    capture = json.loads(args.answers.read_text())
    expected = {(row['id'], row['mode']) for row in capture['results']}
    if len(expected) != len(capture['results']):
        raise ValueError('Capture contains duplicate answer identities')
    if args.template:
        if args.output.exists():
            raise ValueError('Do not overwrite an existing review worksheet')
        report = Reviews(answers_sha256=digest(args.answers.read_bytes()), reviewer_kind='pending',
                         reviewer_name='', rubric=RUBRIC,
                         rows=[ReviewRow(id=row['id'], mode=row['mode']) for row in capture['results']]).model_dump()
    else:
        reviews = Reviews.model_validate_json(args.reviews.read_bytes())
        if (reviews.answers_sha256 != digest(args.answers.read_bytes())
                or len(reviews.rows) != len(expected) or {(row.id, row.mode) for row in reviews.rows} != expected):
            raise ValueError('Reviews must match the exact capture and answer identities')
        if reviews.reviewer_kind != 'pending' and not reviews.reviewer_name.strip():
            raise ValueError('Identify the reviewer')
        modes = {}
        for mode in sorted({row.mode for row in reviews.rows}):
            subset = [row for row in reviews.rows if row.mode == mode]
            completed = [row for row in subset if row.complete() and reviews.reviewer_kind != 'pending']
            modes[mode] = {'total': len(subset), 'reviewed': len(completed), 'pending': len(subset) - len(completed),
                           'support': dict(Counter(row.support for row in completed)),
                           'citation_support': dict(Counter(row.citation_support for row in completed)),
                           'style_mean': statistics.mean(row.style for row in completed if row.style is not None) if completed else None,
                           'helpfulness_mean': statistics.mean(row.helpfulness for row in completed if row.helpfulness is not None) if completed else None,
                           'extrapolation': dict(Counter(row.extrapolation for row in completed)),
                           'boundaries': dict(Counter(row.boundary for row in completed)),
                           'fabricated_quotations': [row.id for row in completed if row.fabricated_quotation],
                           'unsupported_attributions': [row.id for row in completed if row.unsupported_attribution]}
        status = {'pending': 'human review pending', 'agent': 'provisional agent review; human review unverified',
                  'human': 'human-authored review; inspect reviewer identity and notes'}[reviews.reviewer_kind]
        report = {'answers_sha256': reviews.answers_sha256, 'reviews_sha256': digest(args.reviews.read_bytes()),
                  'split': capture['split'], 'review_status': status, 'reviewer': reviews.reviewer_name, 'modes': modes}
    save_json(args.output, report)
    return report


if __name__ == '__main__':
    main()

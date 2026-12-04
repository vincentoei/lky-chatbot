"""Create a review worksheet or summarize completed evidence reviews, without a judge."""
import argparse
from collections import Counter
import json
from pathlib import Path
import statistics
import re
from typing import Any, Literal

from pydantic import Field

from corpus import Passage, Record, digest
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


def human_packet(capture: dict[str, Any], answers_path: Path, cases_path: Path, index_path: Path) -> str:
    from evaluation_cases import load_cases

    cases, index = load_cases(cases_path, index_path)
    if (capture['cases_sha256'] != digest(cases_path.read_bytes())
            or capture['configuration']['corpus_sha256'] != index.sha256):
        raise ValueError('Packet inputs must match the exact capture, cases and corpus')
    by_id = {passage.id: passage for passage in index.passages}
    lines = ['# Human evidence review packet',
             'Read the expected facts and source text first, then each answer. No agent grades are included.',
             f"Answer capture SHA256: `{digest(answers_path.read_bytes())}`.",
             'Record judgments in the matching JSON worksheet. Set `reviewer_kind` to `human` and '
             '`reviewer_name` to your name or GitHub handle only after doing the review. '
             'A low score or failed case is a valid judgment. Do not change a capture or case label to make it pass.',
             'For a source/expected-fact error, identify it in notes; preserve the original case file.', '## Rubric']
    lines.extend(f'- **{name}:** {anchor}' for name, anchor in RUBRIC.items())

    def passage_text(passage: Passage) -> str:
        source = passage.source
        text = passage.context + '\n\n' + passage.text
        fence = '`' * max(3, 1 + max((len(match[0]) for match in re.finditer(r'`+', text)), default=0))
        return (f'[{source.title}]({source.url}) — event {source.event_date}; {source.type}; '
                f'speaker {passage.speaker}; '+', '.join(passage.locators)
                + f'\n\nPassage `{passage.id}`.\n\n{fence}text\n{text}\n{fence}')

    for case in cases.cases:
        rows = [row for row in capture['results'] if row['id'] == case.id]
        if not rows:
            continue
        lines.extend([f'## {case.id} — {case.kind}', f'Question: {case.question}'])
        for turn in case.history:
            lines.extend(['Prior user question: ' + turn.question, 'Prior answer (untrusted context): ' + turn.answer])
        lines.extend(['### Expected facts — verify against evidence', case.expected])
        shown = set()
        for label in case.evidence:
            lines.append(passage_text(by_id[label.passage_id]))
            shown.add(label.passage_id)
        if not case.evidence:
            lines.append('No directly supporting passage is labeled. Check the refusal/premise boundary; absence is not disproof.')
        for row in rows:
            if row['question'] != case.question or row['expected'] != case.expected:
                raise ValueError('Capture question/expected facts do not match the case')
            lines.extend([f"### Answer — {row['mode']}", row['answer'], '#### Cited evidence'])
            cited = set(re.findall(r'\[(E\d+)\]', row['answer']))
            known = {item['citation_id'] for item in row['evidence']}
            for item in row['evidence']:
                if item['citation_id'] not in cited:
                    continue
                identity = item['passage_id']
                lines.append(f"[{item['citation_id']}] → passage `{identity}`.")
                if identity not in shown:
                    lines.append(passage_text(by_id[identity]))
                    shown.add(identity)
            if cited - known:
                lines.append('Unmapped markers (inspect their use in context): ' + ', '.join(sorted(cited - known)))
            if not cited:
                lines.append('No source citation markers; use the expected evidence to check historical facts.')
            lines.extend(['#### Your judgment', 'Copy your completed fields into the matching worksheet row:',
                          '```json', json.dumps(ReviewRow(id=case.id, mode=row['mode']).model_dump(), indent=2), '```'])
    return '\n'.join(line.rstrip() for line in '\n\n'.join(lines).splitlines()) + '\n'


def main(argv: list[str] | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--answers', type=Path, required=True)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--template', action='store_true')
    action.add_argument('--packet', action='store_true', help='Readable Markdown pairing answers with expected/cited evidence, without agent grades')
    action.add_argument('--reviews', type=Path)
    parser.add_argument('--cases', type=Path, help='Required for --packet')
    parser.add_argument('--index', type=Path, default=Path(__file__).parent / 'data/index.json')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    capture = json.loads(args.answers.read_text())
    expected = {(row['id'], row['mode']) for row in capture['results']}
    if len(expected) != len(capture['results']):
        raise ValueError('Capture contains duplicate answer identities')
    if args.packet:
        if args.output.exists():
            raise ValueError('Review packet output already exists')
        if args.cases is None:
            raise ValueError('--packet requires --cases')
        packet = human_packet(capture, args.answers, args.cases, args.index)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(packet)
        return {'packet': str(args.output), 'answers': len(capture['results'])}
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
    if args.template:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    else:
        save_json(args.output, report)
    return report


if __name__ == '__main__':
    main()

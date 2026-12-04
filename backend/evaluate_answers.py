"""Opt-in real-model experiment. Saves evidence for review; never grades quality.

Run --help for retrieval, answers and freeze commands. Output files are immutable;
reruns need a new filename and are explicitly additional exposures of the set.
"""
import argparse
import asyncio
import json
import math
import os
from pathlib import Path
import time
from typing import Any

import httpx

from app import create_app, generate
from benchmark_corpus import QueryVectors, ReviewedCase
from conversation import bound_history
from corpus import DenseIndex, digest, embed
from evaluate_retrieval import compare
from evaluation_cases import BASELINE_PROMPT, EvaluationSet, configuration, load_cases, now
from prepare import save_json
from retrieval import RetrievalConfig, evidence_item

EVALUATION_CAP_USD = 2.90
NEXT_REQUEST_ALLOWANCE_USD = 0.10


class Budget:
    """Observed limits, not a billing guarantee; preserve one ledger across runs."""
    def __init__(self, path: Path, transport: httpx.AsyncBaseTransport | None):
        self.path = path
        self.transport = transport

    async def check(self) -> dict[str, Any]:
        async with httpx.AsyncClient(transport=self.transport, timeout=15) as client:
            response = await client.get('https://openrouter.ai/api/v1/key', headers={
                'Authorization': f"Bearer {os.environ['OPENROUTER_API_KEY']}"})
            response.raise_for_status()
        data = response.json()['data']
        snapshot = {key: data.get(key) for key in ('limit', 'limit_remaining', 'usage')}
        if any(not isinstance(value, (float, int)) or not math.isfinite(value) or value < 0
               for value in snapshot.values()):
            raise ValueError('Finite capped project key and usage required')
        if snapshot['limit'] > 10 or snapshot['limit_remaining'] < 4 + NEXT_REQUEST_ALLOWANCE_USD:
            raise ValueError('Project cap at most $10 and $4 reviewer reserve required')
        ledger: dict[str, Any] = json.loads(self.path.read_text()) if self.path.exists() else {
            'started_at': now(), 'before': snapshot, 'evaluation_cap_usd': EVALUATION_CAP_USD,
            'reviewer_reserve_usd': 4, 'observations': []}
        spent = snapshot['usage'] - ledger['before']['usage']
        if spent < 0 or spent + NEXT_REQUEST_ALLOWANCE_USD > EVALUATION_CAP_USD:
            raise ValueError('Evaluation allocation exhausted or key usage reset')
        prior_usage = ledger.get('prior_project_usage_usd', 0)
        if (not isinstance(prior_usage, (float, int)) or isinstance(prior_usage, bool)
                or not math.isfinite(prior_usage) or prior_usage < 0):
            raise ValueError('Finite prior project usage required')
        project_remaining = 10 - prior_usage - snapshot['usage']
        if project_remaining < 4 + NEXT_REQUEST_ALLOWANCE_USD:
            raise ValueError('Insufficient combined project allowance for reviewer reserve and next request')
        snapshot['project_allowance_remaining'] = project_remaining
        async with httpx.AsyncClient(transport=self.transport, timeout=15) as client:
            response = await client.get('https://openrouter.ai/api/v1/credits', headers={
                'Authorization': f"Bearer {os.environ['OPENROUTER_API_KEY']}"})
            response.raise_for_status()
        credits = response.json()['data']
        totals = [credits.get(field) for field in ('total_credits', 'total_usage')]
        if any(not isinstance(value, (float, int)) or isinstance(value, bool)
               or not math.isfinite(value) or value < 0 for value in totals):
            raise ValueError('Finite account credit metadata required to verify reviewer reserve')
        account_remaining = totals[0] - totals[1]
        if account_remaining < 4 + NEXT_REQUEST_ALLOWANCE_USD:
            raise ValueError('Insufficient account credit for reviewer reserve and next request')
        snapshot['account_credit_remaining'] = account_remaining
        ledger['observations'].append({'at': now(), **snapshot, 'observed_increment_usd': spent})
        save_json(self.path, ledger)
        return snapshot


def require_new_output(path: Path) -> None:
    if path.exists():
        raise ValueError(f'Output already exists: {path}; use a new path to preserve prior runs')


def require_freeze(args: argparse.Namespace, index: DenseIndex) -> dict[str, Any]:
    if args.freeze is None:
        raise ValueError('Held-out runs require --freeze')
    frozen: dict[str, Any] = json.loads(args.freeze.read_text())
    if frozen['configuration'] != configuration(index) or frozen['cases_sha256'] != digest(args.cases.read_bytes()):
        raise ValueError('Frozen configuration or case labels changed; do not call this an untouched held-out run')
    return frozen


async def retrieval(args: argparse.Namespace, cases: EvaluationSet, index: DenseIndex,
                    transport: httpx.AsyncBaseTransport | None) -> dict[str, Any]:
    if args.split == 'held-out':
        require_freeze(args, index)
    selected = [case for case in cases.cases if case.split == args.split and case.retrieval_eligible]
    if not selected:
        raise ValueError('No eligible retrieval cases')
    labels = [ReviewedCase(id=case.id, question=case.question,
                           relevant_source_ids=sorted({label.source_id for label in case.evidence}),
                           relevant_passage_ids=[label.passage_id for label in case.evidence]) for case in selected]
    if args.query_vectors.exists():
        vectors = QueryVectors.model_validate_json(args.query_vectors.read_bytes())
    else:
        if not args.paid or args.ledger is None:
            raise ValueError('Uncached queries require --paid and --ledger')
        guard = Budget(args.ledger, transport)
        await guard.check()
        questions = [case.question for case in selected]
        vectors = QueryVectors(embedding=index.config, questions=questions,
                              vectors=await embed(questions, index.config, os.environ['OPENROUTER_API_KEY'], transport))
        save_json(args.query_vectors, vectors.model_dump())
        await guard.check()
    defaults = RetrievalConfig.from_env().model_dump()
    configs = [RetrievalConfig.model_validate({**defaults, 'mode': mode}) for mode in ('bm25', 'dense', 'hybrid')]
    report = compare(args.index, labels, vectors, configs, args.repeat)
    report.update(at=now(), split=args.split, cases_sha256=digest(args.cases.read_bytes()),
                  query_vectors_sha256=digest(args.query_vectors.read_bytes()),
                  freeze_sha256=digest(args.freeze.read_bytes()) if args.freeze else None)
    return report


def freeze(args: argparse.Namespace, index: DenseIndex) -> dict[str, Any]:
    development = json.loads(args.development.read_text())
    current = configuration(index)
    prior = json.loads(json.dumps(development['configuration']))
    # Bookkeeping/guard fixes in this runner do not change the served generator,
    # retriever or resolver. Retain both hashes rather than relabeling captures.
    prior_runner = prior['code_sha256'].pop('evaluate_answers.py')
    serving = json.loads(json.dumps(current))
    serving['code_sha256'].pop('evaluate_answers.py')
    cases, _ = load_cases(args.cases, args.index)
    prior_cases = cases
    prior_cases_path = args.cases
    if args.retests:
        if args.prior_cases is None:
            raise ValueError('Follow-up retests require --prior-cases')
        prior_cases, _ = load_cases(args.prior_cases, args.index)
        prior_cases_path = args.prior_cases
        # This narrow reuse is only for a resolver/harness correction. Any
        # generator, prompt, corpus or retrieval change needs a full new pass.
        prior['code_sha256'].pop('conversation.py')
        serving['code_sha256'].pop('conversation.py')
    expected = {(case.id, mode) for case in prior_cases.cases if case.split == 'development'
                for mode in ('prompt-only', 'dense', 'hybrid')}
    actual = {(row['id'], row['mode']) for row in development['results']}
    if (development['split'] != 'development' or prior != serving or actual != expected
            or development['cases_sha256'] != digest(prior_cases_path.read_bytes())
            or len(development['results']) != 60 or not all(row['complete'] for row in development['results'])):
        raise ValueError('Freeze requires complete 20-case, three-mode development on the current configuration')
    provenance: dict[str, Any] = {}
    if args.retests:
        retests = json.loads(args.retests.read_text())
        old_rows = {(row['id'], row['mode']): row for row in development['results']}
        current_cases = {case.id: case for case in cases.cases if case.split == 'development'}
        affected = {case.id for case in current_cases.values() if case.history or any(
            (case.id, mode) not in old_rows
            or old_rows[(case.id, mode)]['question'] != case.question
            or old_rows[(case.id, mode)].get('history', []) != [turn.model_dump() for turn in case.history]
            or old_rows[(case.id, mode)]['expected'] != case.expected
            for mode in ('prompt-only', 'dense', 'hybrid'))}
        required = {(identity, mode) for identity in affected for mode in ('prompt-only', 'dense', 'hybrid')}
        rows = retests['results']
        if (retests['split'] != 'development' or retests['configuration'] != current
                or retests['cases_sha256'] != digest(args.cases.read_bytes())
                or len(rows) != len(required) or {(row['id'], row['mode']) for row in rows} != required
                or not all(row['complete'] for row in rows)):
            raise ValueError('Current three-mode retests required for every follow-up or changed development case')
        for row in rows:
            case = current_cases[row['id']]
            if (row['question'] != case.question or row['expected'] != case.expected
                    or row['history'] != [turn.model_dump() for turn in case.history]):
                raise ValueError('Development retests do not match the current case inputs')
        provenance = {'development_retests_sha256': digest(args.retests.read_bytes()),
                      'prior_cases_sha256': digest(prior_cases_path.read_bytes()),
                      'development_retested_cases': sorted(affected),
                      'development_scope': 'Historical full development pass plus current three-mode follow-up/new-case retests; not a full new 60-answer pass'}
    return {'frozen_at': now(), 'cases_sha256': digest(args.cases.read_bytes()),
            'development_sha256': digest(args.development.read_bytes()), 'selected_mode': args.mode,
            'development_runner_sha256': prior_runner,
            'selection_rationale': args.rationale, 'configuration': current,
            'human_review_status': 'pending; this manifest records an agent-selected candidate, not human approval',
            'held_out_tuning': 'none on this case file\'s held-out subset at freeze; disclose previously exposed cases used for development',
            **provenance}


async def answers(args: argparse.Namespace, cases: EvaluationSet, index: DenseIndex,
                  transport: httpx.AsyncBaseTransport | None) -> dict[str, Any]:
    if not args.paid or args.ledger is None:
        raise ValueError('Generation requires explicit --paid and --ledger')
    current = configuration(index)
    modes = ['prompt-only', 'dense', 'hybrid']
    selected = [case for case in cases.cases if case.split == args.split]
    if args.case_ids:
        if args.split == 'held-out':
            raise ValueError('Held-out runs must use the complete frozen set')
        wanted = set(args.case_ids)
        if not wanted.issubset({case.id for case in selected}):
            raise ValueError('Unknown development case selection')
        selected = [case for case in selected if case.id in wanted]
    frozen = None
    if args.split == 'held-out':
        frozen = require_freeze(args, index)
        modes = ['prompt-only', frozen['selected_mode']]
    guard = Budget(args.ledger, transport)
    report: dict[str, Any] = {'started_at': now(), 'split': args.split,
                              'cases_sha256': digest(args.cases.read_bytes()), 'configuration': current,
                              'review_status': 'human evidence review required; no automatic quality grades',
                              'freeze_sha256': digest(args.freeze.read_bytes()) if frozen else None,
                              'case_selection': [case.id for case in selected],
                              'budget_before': await guard.check(), 'results': []}
    save_json(args.output, report)
    # Only this local process is enabled; never reconfigure a remote deployment.
    os.environ['INDEX_PATH'] = str(args.index.resolve())
    os.environ['API_ACCESS_TOKEN'] = 'local-evaluation-only'
    os.environ['DEMO_ENABLED'] = 'true'
    original_mode = os.environ.get('RETRIEVAL_MODE')
    try:
        for case in selected:
            for mode in modes:
                await guard.check()
                started = time.perf_counter()
                diagnostics: list[dict[str, Any]] = []
                events = []
                if mode == 'prompt-only':
                    events = [json.loads(chunk) async for chunk in generate(case.question,
                              os.environ['OPENROUTER_API_KEY'], current['generator'], transport, [],
                              bound_history(case.history), system_prompt=BASELINE_PROMPT)]
                else:
                    os.environ['RETRIEVAL_MODE'] = mode
                    application = create_app(transport, diagnostics_sink=diagnostics.append)
                    async with application.router.lifespan_context(application):
                        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=application), base_url='http://local') as client:
                            response = await client.post('/chat', json={'question': case.question,
                                'history': [turn.model_dump() for turn in case.history]},
                                headers={'Authorization': 'Bearer local-evaluation-only'})
                    if response.status_code == 200:
                        events = [json.loads(line) for line in response.text.splitlines() if line]
                    else:
                        events = [{'type': 'error', 'status': response.status_code}]
                complete = bool(events and events[-1]['type'] == 'done' and events[-1].get('finish_reason') == 'stop')
                selected_ids = diagnostics[0]['selected_passage_ids'] if diagnostics else []
                by_id = {passage.id: passage for passage in index.passages}
                report['results'].append({'id': case.id, 'mode': mode, 'at': now(), 'question': case.question,
                    'history': [turn.model_dump() for turn in case.history], 'expected': case.expected,
                    'answer': ''.join(event['text'] for event in events if event['type'] == 'delta'),
                    'events': events, 'complete': complete, 'elapsed_ms': (time.perf_counter() - started) * 1000,
                    'diagnostics': diagnostics[0] if diagnostics else None,
                    'evidence': [evidence_item(by_id[identity], position) for position, identity in enumerate(selected_ids, 1)]})
                save_json(args.output, report)
                report['budget_after'] = await guard.check()
                save_json(args.output, report)
                print(json.dumps({'case': case.id, 'mode': mode, 'complete': complete}), flush=True)
                if not complete:
                    raise ValueError('Incomplete answer saved; inspect before any rerun')
    finally:
        if original_mode is None:
            os.environ.pop('RETRIEVAL_MODE', None)
        else:
            os.environ['RETRIEVAL_MODE'] = original_mode
    report['finished_at'] = now()
    return report


def main(argv: list[str] | None = None, *, transport: httpx.AsyncBaseTransport | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cases', type=Path, required=True)
    parser.add_argument('--index', type=Path, default=Path(__file__).parent / 'data/index.json')
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('retrieval', 'answers', 'freeze'):
        command = commands.add_parser(name)
        command.add_argument('--output', type=Path, required=True)
        if name != 'freeze':
            command.add_argument('--split', choices=('development', 'held-out'), required=True)
            command.add_argument('--paid', action='store_true')
            command.add_argument('--ledger', type=Path)
            command.add_argument('--freeze', type=Path)
        if name == 'retrieval':
            command.add_argument('--query-vectors', type=Path, required=True)
            command.add_argument('--repeat', type=int, choices=range(1, 201), default=25)
        if name == 'answers':
            command.add_argument('--case', action='append', dest='case_ids', help='Development only; repeat to select targeted regressions')
        if name == 'freeze':
            command.add_argument('--development', type=Path, required=True)
            command.add_argument('--prior-cases', type=Path, help='Original labels for the full historical development pass')
            command.add_argument('--retests', type=Path, help='Current three-mode retests for a resolver/harness-only correction')
            command.add_argument('--mode', choices=('dense', 'hybrid'), required=True)
            command.add_argument('--rationale', required=True)
    args = parser.parse_args(argv)
    require_new_output(args.output)
    cases, index = load_cases(args.cases, args.index)
    if args.command == 'freeze':
        report = freeze(args, index)
    else:
        report = asyncio.run(retrieval(args, cases, index, transport) if args.command == 'retrieval'
                             else answers(args, cases, index, transport))
    save_json(args.output, report)
    return report


if __name__ == '__main__':
    main()

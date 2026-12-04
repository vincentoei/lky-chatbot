"""Evaluation artifacts are the public boundary; provider responses are synthetic."""
import json
import asyncio

import httpx
import pytest

from corpus import digest


def experiment(tmp_path, fixed_corpus):
    cases = []
    for i in range(30):
        cases.append({"id": f"case-{i}", "split": "development" if i < 20 else "held-out",
                      "kind": "factual", "question": "What does the sports account discuss?",
                      "expected": "Sports, not defence.", "retrieval_eligible": True,
                      "evidence": [{"passage_id": "sports", "source_id": json.loads(fixed_corpus.read_text())["passages"][0]["source"]["id"],
                                    "text_sha256": digest(json.loads(fixed_corpus.read_text())["passages"][-1]["text"].encode()),
                                    "locators": ["section 1"]}], "history": []})
    path = tmp_path / "cases.json"
    path.write_text(json.dumps({"schema_version": 1, "prepared_at": "2026-01-01T00:00:00+00:00",
                               "corpus_sha256": digest(fixed_corpus.read_bytes()), "label_author": "Synthetic fixture",
                               "split_policy": "Synthetic fixture", "relevance_convention": "Known support", "cases": cases}))
    return path


def provider(request):
    if request.url.path.endswith('/key'):
        return httpx.Response(200, json={"data": {"limit": 10, "limit_remaining": 7, "usage": 3}})
    if request.url.path.endswith('/credits'):
        return httpx.Response(200, json={"data": {"total_credits": 10, "total_usage": 3}})
    payload = json.loads(request.content)
    if request.url.path.endswith('/embeddings'):
        return httpx.Response(200, json={"data": [{"index": i, "embedding": [-1, 0, 0]}
                                                  for i, _ in enumerate(payload['input'])]})
    return httpx.Response(200, text='data: {"choices":[{"delta":{"content":"Sports [E1]."},"finish_reason":"stop"}]}\n\ndata: [DONE]\n\n')


def test_capture_compares_baseline_and_rag_then_pins_before_held_out(tmp_path, fixed_corpus, monkeypatch):
    from evaluate_answers import main

    monkeypatch.setenv('OPENROUTER_API_KEY', 'synthetic')
    cases = experiment(tmp_path, fixed_corpus)
    ledger = tmp_path / 'budget.json'
    dev = tmp_path / 'development.json'
    common = ['--cases', str(cases), '--index', str(fixed_corpus)]
    main([*common, 'answers', '--split', 'development', '--output', str(dev), '--ledger', str(ledger), '--paid'],
         transport=httpx.MockTransport(provider))

    report = json.loads(dev.read_text())
    assert len(report['results']) == 60
    baseline, dense = report['results'][:2]
    assert baseline['mode'] == 'prompt-only' and baseline['diagnostics'] is None
    assert dense['mode'] == 'dense' and dense['evidence'][0]['passage_id'] == 'sports'
    assert dense['diagnostics']['resolution']['retrieval_question'] == 'What does the sports account discuss?'
    assert baseline['complete'] and dense['complete']
    assert report['configuration']['generation']['max_tokens'] == 1024
    freeze = tmp_path / 'freeze.json'
    main([*common, 'freeze', '--development', str(dev), '--mode', 'dense',
          '--rationale', 'Synthetic report smoke check', '--output', str(freeze)])
    held = tmp_path / 'held-out.json'
    main([*common, 'answers', '--split', 'held-out', '--freeze', str(freeze), '--output', str(held),
          '--ledger', str(ledger), '--paid'], transport=httpx.MockTransport(provider))
    final = json.loads(held.read_text())
    assert len(final['results']) == 20
    assert {row['mode'] for row in final['results']} == {'prompt-only', 'dense'}
    assert final['freeze_sha256'] == digest(freeze.read_bytes())
    with pytest.raises(ValueError, match='exists'):
        main([*common, 'answers', '--split', 'held-out', '--freeze', str(freeze), '--output', str(held),
              '--ledger', str(ledger), '--paid'], transport=httpx.MockTransport(provider))


def test_targeted_development_is_saved_but_cannot_be_used_as_full_development(tmp_path, fixed_corpus, monkeypatch):
    from evaluate_answers import main

    monkeypatch.setenv('OPENROUTER_API_KEY', 'synthetic')
    cases = experiment(tmp_path, fixed_corpus)
    output = tmp_path / 'targeted.json'
    common = ['--cases', str(cases), '--index', str(fixed_corpus)]
    main([*common, 'answers', '--split', 'development', '--case', 'case-0', '--case', 'case-1',
          '--paid', '--ledger', str(tmp_path / 'budget.json'), '--output', str(output)],
         transport=httpx.MockTransport(provider))
    report = json.loads(output.read_text())
    assert len(report['results']) == 6
    assert {row['id'] for row in report['results']} == {'case-0', 'case-1'}
    assert report['case_selection'] == ['case-0', 'case-1']
    with pytest.raises(ValueError, match='complete'):
        main([*common, 'freeze', '--development', str(output), '--mode', 'dense', '--rationale', 'partial',
              '--output', str(tmp_path / 'freeze.json')])
    with pytest.raises(ValueError, match='Held-out.*complete'):
        main([*common, 'answers', '--split', 'held-out', '--case', 'case-20', '--paid',
              '--ledger', str(tmp_path / 'budget.json'), '--output', str(tmp_path / 'held.json')],
             transport=httpx.MockTransport(provider))


def test_followup_only_freeze_requires_current_retests_and_retains_prior_provenance(tmp_path, fixed_corpus, monkeypatch):
    from evaluate_answers import main

    monkeypatch.setenv('OPENROUTER_API_KEY', 'synthetic')
    prior_cases = experiment(tmp_path, fixed_corpus)
    old = tmp_path / 'prior-answers.json'
    ledger = tmp_path / 'budget.json'
    common = ['--index', str(fixed_corpus)]
    main([*common, '--cases', str(prior_cases), 'answers', '--split', 'development',
          '--paid', '--ledger', str(ledger), '--output', str(old)], transport=httpx.MockTransport(provider))
    # Historical artifact fixture: only resolver code differs from this runner.
    prior = json.loads(old.read_text())
    prior['configuration']['code_sha256']['conversation.py'] = '0' * 64
    old.write_text(json.dumps(prior))
    current_cases = tmp_path / 'current-cases.json'
    payload = json.loads(prior_cases.read_text())
    payload['cases'][0]['history'] = [{'question': 'What happened in 1971?', 'answer': 'Prior topic.'}]
    payload['cases'][19]['id'] = 'new-case'
    payload['cases'][19]['question'] = 'Describe the sports account.'
    current_cases.write_text(json.dumps(payload))
    retests = tmp_path / 'retests.json'
    main([*common, '--cases', str(current_cases), 'answers', '--split', 'development',
          '--case', 'case-0', '--case', 'new-case', '--paid', '--ledger', str(ledger), '--output', str(retests)],
         transport=httpx.MockTransport(provider))
    args = [*common, '--cases', str(current_cases), 'freeze', '--development', str(old),
            '--prior-cases', str(prior_cases), '--retests', str(retests), '--mode', 'dense',
            '--rationale', 'Synthetic follow-up correction; historical outputs retain their original code.']
    output = tmp_path / 'new-freeze.json'
    frozen = main([*args, '--output', str(output)])
    assert frozen['development_sha256'] == digest(old.read_bytes())
    assert frozen['development_retests_sha256'] == digest(retests.read_bytes())
    assert frozen['prior_cases_sha256'] == digest(prior_cases.read_bytes())
    assert frozen['cases_sha256'] == digest(current_cases.read_bytes())
    valid_retests = json.loads(retests.read_text())
    incomplete = json.loads(retests.read_text())
    incomplete['results'].pop()
    retests.write_text(json.dumps(incomplete))
    with pytest.raises(ValueError, match='retests'):
        main([*args, '--output', str(tmp_path / 'invalid-freeze.json')])
    retests.write_text(json.dumps(valid_retests))
    prior['configuration']['code_sha256']['app.py'] = '0' * 64
    old.write_text(json.dumps(prior))
    with pytest.raises(ValueError, match='complete'):
        main([*args, '--output', str(tmp_path / 'changed-generator-freeze.json')])


def test_freeze_rejects_sixty_copies_of_one_answer(tmp_path, fixed_corpus):
    from evaluate_answers import main
    from evaluation_cases import configuration, load_cases

    cases = experiment(tmp_path, fixed_corpus)
    _, index = load_cases(cases, fixed_corpus)
    dev = tmp_path / 'development.json'
    dev.write_text(json.dumps({'split': 'development', 'cases_sha256': digest(cases.read_bytes()),
                              'configuration': configuration(index),
                              'results': [{'id': 'case-0', 'mode': 'dense', 'complete': True}] * 60}))
    with pytest.raises(ValueError, match='complete'):
        main(['--cases', str(cases), '--index', str(fixed_corpus), 'freeze', '--development', str(dev),
              '--mode', 'dense', '--rationale', 'test', '--output', str(tmp_path / 'freeze.json')])


def test_held_out_retrieval_requires_a_freeze_even_with_cached_vectors(tmp_path, fixed_corpus):
    from evaluate_answers import main

    cases = experiment(tmp_path, fixed_corpus)
    cache = tmp_path / 'vectors.json'
    cache.write_text(json.dumps({'embedding': json.loads(fixed_corpus.read_text())['embedding'],
                                 'questions': ['What does the sports account discuss?'] * 10,
                                 'vectors': [[-1, 0, 0]] * 10}))
    with pytest.raises(ValueError, match='freeze'):
        main(['--cases', str(cases), '--index', str(fixed_corpus), 'retrieval', '--split', 'held-out',
              '--query-vectors', str(cache), '--output', str(tmp_path / 'held-retrieval.json')])


@pytest.mark.parametrize('snapshot', [
    {'limit': 10, 'limit_remaining': 4.09, 'usage': 5.91},
    {'limit': None, 'limit_remaining': None, 'usage': 0},
    {'limit': 11, 'limit_remaining': 8, 'usage': 3},
])
def test_paid_runner_stops_before_generation_when_reserve_is_unavailable(tmp_path, fixed_corpus, monkeypatch, snapshot):
    from evaluate_answers import main

    monkeypatch.setenv('OPENROUTER_API_KEY', 'synthetic')
    def denied(request):
        assert request.url.path.endswith('/key'), 'No paid call should happen'
        return httpx.Response(200, json={'data': snapshot})
    cases = experiment(tmp_path, fixed_corpus)
    with pytest.raises(ValueError):
        main(['--cases', str(cases), '--index', str(fixed_corpus), 'answers', '--split', 'development',
              '--paid', '--ledger', str(tmp_path / 'budget.json'), '--output', str(tmp_path / 'answers.json')],
             transport=httpx.MockTransport(denied))


def test_cumulative_evaluation_allocation_is_shared_across_runs(tmp_path, monkeypatch):
    from evaluate_answers import Budget

    monkeypatch.setenv('OPENROUTER_API_KEY', 'synthetic')
    ledger = tmp_path / 'budget.json'
    ledger.write_text(json.dumps({'before': {'usage': 0.1}, 'observations': []}))
    with pytest.raises(ValueError, match='allocation'):
        asyncio.run(Budget(ledger, httpx.MockTransport(provider)).check())


def test_paid_runner_requires_funded_account_reserve_not_just_key_allowance(tmp_path, fixed_corpus, monkeypatch):
    from evaluate_answers import main

    monkeypatch.setenv('OPENROUTER_API_KEY', 'synthetic')
    cases = experiment(tmp_path, fixed_corpus)

    def unfunded(request):
        if request.url.path.endswith('/key'):
            return httpx.Response(200, json={'data': {'limit': 10, 'limit_remaining': 6.4394, 'usage': 3.5606}})
        if request.url.path.endswith('/credits'):
            return httpx.Response(200, json={'data': {'total_credits': 25, 'total_usage': 21.5346}})
        raise AssertionError('Paid work attempted with account credit below reviewer reserve')

    with pytest.raises(ValueError, match='account.*reserve'):
        main(['--cases', str(cases), '--index', str(fixed_corpus), 'answers', '--split', 'development',
              '--paid', '--ledger', str(tmp_path / 'budget.json'), '--output', str(tmp_path / 'answers.json')],
             transport=httpx.MockTransport(unfunded))


@pytest.mark.parametrize('credits', [
    {'total_credits': None, 'total_usage': 0},
    {'total_credits': 10, 'total_usage': float('nan')},
    {'total_credits': True, 'total_usage': 0},
    {'total_credits': 10, 'total_usage': -1},
])
def test_paid_runner_fails_closed_on_invalid_account_credit_metadata(tmp_path, monkeypatch, credits):
    from evaluate_answers import Budget

    monkeypatch.setenv('OPENROUTER_API_KEY', 'synthetic')
    def invalid(request):
        if request.url.path.endswith('/credits'):
            return httpx.Response(200, content=json.dumps({'data': credits}).encode())
        return provider(request)
    with pytest.raises(ValueError, match='account credit metadata'):
        asyncio.run(Budget(tmp_path / 'budget.json', httpx.MockTransport(invalid)).check())


def test_other_project_keys_count_toward_the_ten_dollar_project_limit(tmp_path, monkeypatch):
    from evaluate_answers import Budget

    monkeypatch.setenv('OPENROUTER_API_KEY', 'synthetic')
    ledger = tmp_path / 'budget.json'
    ledger.write_text(json.dumps({'before': {'usage': 3}, 'prior_project_usage_usd': 3.0, 'observations': []}))
    with pytest.raises(ValueError, match='project.*reserve'):
        asyncio.run(Budget(ledger, httpx.MockTransport(provider)).check())


def test_incomplete_stream_is_preserved_and_stops_further_paid_answers(tmp_path, fixed_corpus, monkeypatch):
    from evaluate_answers import main

    monkeypatch.setenv('OPENROUTER_API_KEY', 'synthetic')
    def incomplete(request):
        if request.url.path.endswith('/completions'):
            return httpx.Response(200, text='data: {"choices":[{"delta":{"content":"Partial"}}]}\n\n')
        return provider(request)
    cases = experiment(tmp_path, fixed_corpus)
    output = tmp_path / 'answers.json'
    with pytest.raises(ValueError, match='Incomplete'):
        main(['--cases', str(cases), '--index', str(fixed_corpus), 'answers', '--split', 'development',
              '--paid', '--ledger', str(tmp_path / 'budget.json'), '--output', str(output)],
             transport=httpx.MockTransport(incomplete))
    rows = json.loads(output.read_text())['results']
    assert len(rows) == 1 and rows[0]['answer'] == 'Partial' and not rows[0]['complete']

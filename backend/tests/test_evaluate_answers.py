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

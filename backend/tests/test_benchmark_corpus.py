"""Compare real artifact loading/search at the corpus boundary, with synthetic evidence."""
import json


def test_growth_report_separates_new_source_coverage_from_retrieval_and_measures_both_snapshots(tmp_path, fixed_corpus):
    from benchmark_corpus import main

    baseline = fixed_corpus
    artifact = json.loads(baseline.read_text())
    extra = {**artifact['passages'][0], 'id': 'new-evidence', 'text': 'Synthetic new school policy evidence.'}
    extra['source'] = {**extra['source'], 'id': 'new-source'}
    artifact['passages'].append(extra)
    artifact['vectors'].append([0, 1, 0])
    candidate = tmp_path / 'candidate.json'
    candidate.write_text(json.dumps(artifact))
    cases = tmp_path / 'cases.json'
    cases.write_text(json.dumps([{'id': 'new-school-policy', 'question': 'Synthetic school policy?',
                                'relevant_source_ids': ['new-source']}]))
    queries = tmp_path / 'queries.json'
    queries.write_text(json.dumps({'embedding': artifact['embedding'], 'questions': ['Synthetic school policy?'],
                                  'vectors': [[0, 1, 0]]}))
    output = tmp_path / 'comparison.json'
    main(['--baseline', str(baseline), '--candidate', str(candidate), '--cases', str(cases),
          '--query-vectors', str(queries), '--output', str(output), '--repeat', '2'])
    report = json.loads(output.read_text())
    before, after = report['baseline'], report['candidate']
    assert before['sources'] == 1 and after['sources'] == 2
    assert before['source_hit_at_5'] == 0 and after['source_hit_at_5'] == 1
    assert before['source_mrr_at_5'] == 0 and after['source_mrr_at_5'] == 1
    assert before['cases'][0]['relevant_sources_present'] == []
    assert after['cases'][0]['relevant_sources_present'] == ['new-source']
    assert after['cases'][0]['ranked_sources'][0] == 'new-source'
    assert after['bytes'] > before['bytes']
    assert after['load_ms'] >= 0 and after['search_p95_ms'] >= 0
    assert before['process_peak_rss_kib'] > 0 and after['process_peak_rss_kib'] > 0
    assert report['network_calls'] == 0

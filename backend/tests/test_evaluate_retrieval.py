"""Compare modes at the evaluation-report boundary, without paid providers."""
import json

import pytest


def inputs(tmp_path, fixed_corpus):
    artifact = json.loads(fixed_corpus.read_text())
    for passage in artifact["passages"]:
        passage["source"] = {**passage["source"], "id": passage["id"]}
    fixed_corpus.write_text(json.dumps(artifact))
    cases = tmp_path / "cases.json"
    cases.write_text(json.dumps([
        {"id": "lexical", "question": "sports", "relevant_source_ids": ["sports"]},
        {"id": "paraphrase", "question": "What perils could departing troops pose?", "relevant_source_ids": ["defence"]},
    ]))
    queries = tmp_path / "queries.json"
    queries.write_text(json.dumps({"embedding": artifact["embedding"],
                                  "questions": ["sports", "What perils could departing troops pose?"],
                                  "vectors": [[1, 0, 0], [1, 0, 0]]}))
    return cases, queries


def test_report_compares_all_modes_on_identical_questions_and_explains_misses(tmp_path, fixed_corpus):
    from evaluate_retrieval import main

    cases, queries = inputs(tmp_path, fixed_corpus)
    output = tmp_path / "comparison.json"
    main(["--index", str(fixed_corpus), "--cases", str(cases), "--query-vectors", str(queries),
          "--output", str(output), "--repeat", "2"])
    report = json.loads(output.read_text())
    assert report["network_calls"] == 0
    assert report["eligible_cases"] == 2
    assert set(report["modes"]) == {"dense", "bm25", "hybrid"}
    dense, lexical, hybrid = [report["modes"][mode] for mode in ("dense", "bm25", "hybrid")]
    assert dense["source_hit_at_5"] == hybrid["source_hit_at_5"] == 1
    assert dense["source_mrr_at_5"] == 0.6
    assert lexical["source_hit_at_5"] == lexical["source_mrr_at_5"] == 0.5
    assert hybrid["source_mrr_at_5"] == 1
    assert lexical["misses"] == ["paraphrase"]
    assert lexical["cases"][0]["diagnostics"]["selected_passage_ids"] == ["sports"]
    assert hybrid["cases"][0]["diagnostics"]["ranking"][0]["passage_id"] == "sports"
    for mode in report["modes"].values():
        assert mode["retrieval_median_ms"] >= 0 and mode["retrieval_p95_ms"] >= 0
        assert len(mode["cases"]) == 2
        assert mode["config"]["rrf_constant"] == 60


def test_report_rejects_cached_vectors_for_different_questions(tmp_path, fixed_corpus):
    from evaluate_retrieval import main

    cases, queries = inputs(tmp_path, fixed_corpus)
    data = json.loads(queries.read_text())
    data["questions"].reverse()
    queries.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="questions"):
        main(["--index", str(fixed_corpus), "--cases", str(cases), "--query-vectors", str(queries),
              "--output", str(tmp_path / "invalid.json")])


def test_passage_labels_do_not_credit_an_unrelated_passage_from_the_same_source(tmp_path, fixed_corpus):
    from evaluate_retrieval import main

    cases, queries = inputs(tmp_path, fixed_corpus)
    artifact = json.loads(fixed_corpus.read_text())
    for passage in artifact["passages"]:
        passage["source"]["id"] = "shared-source"
    fixed_corpus.write_text(json.dumps(artifact))
    labels = json.loads(cases.read_text())
    for row in labels:
        row["relevant_source_ids"] = ["shared-source"]
        row["relevant_passage_ids"] = ["defence"]
    cases.write_text(json.dumps(labels))
    output = tmp_path / "comparison.json"
    main(["--index", str(fixed_corpus), "--cases", str(cases), "--query-vectors", str(queries),
          "--output", str(output), "--repeat", "1"])
    report = json.loads(output.read_text())
    assert report["relevance_unit"] == "passage"
    assert report["modes"]["bm25"]["hit_at_5"] == 0
    assert report["modes"]["bm25"]["misses"] == ["lexical", "paraphrase"]
    assert report["modes"]["dense"]["mrr_at_5"] == 1

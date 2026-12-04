"""Fixed synthetic evidence through the chat API; only provider HTTP is stubbed."""
import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app import create_app


def enable(monkeypatch, mode):
    monkeypatch.setenv("API_ACCESS_TOKEN", "test-access")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-provider")
    monkeypatch.setenv("DEMO_ENABLED", "true")
    monkeypatch.setenv("RETRIEVAL_MODE", mode)


def provider_fixture(evidence_received, calls, vector=None):
    def provider(request):
        calls.append(request.url.path)
        if request.url.path.endswith("/embeddings"):
            return httpx.Response(200, json={"data": [{"index": 0, "embedding": vector or [1, 0, 0]}]})
        payload = json.loads(request.content)
        evidence = json.loads(payload["messages"][1]["content"].split("\n", 1)[1])
        evidence_received.extend(evidence)
        answer = "Fixture response " + " ".join(f'[{item["citation_id"]}]' for item in evidence)
        chunk = {"choices": [{"delta": {"content": answer}, "finish_reason": "stop"}]}
        return httpx.Response(200, text="data: " + json.dumps(chunk) + "\n\ndata: [DONE]\n\n")
    return httpx.MockTransport(provider)


def ask(client, question):
    response = client.post("/chat", json={"question": question},
                           headers={"Authorization": "Bearer test-access"})
    assert response.status_code == 200
    events = [json.loads(line) for line in response.iter_lines() if line]
    assert events[-1] == {"type": "done", "finish_reason": "stop"}
    return events


def test_bm25_specific_term_reaches_generator_and_resolves_evidence(monkeypatch, fixed_corpus):
    enable(monkeypatch, "bm25")
    evidence, calls = [], []
    with TestClient(create_app(provider_fixture(evidence, calls))) as client:
        assert client.get("/health").json()["mode"] == "bm25"
        events = ask(client, "SPORTS!")
    assert [item["passage_id"] for item in evidence] == ["sports"]
    citation = next(event for event in events if event["type"] == "sources")["sources"][0]
    assert citation == evidence[0]
    assert citation["url"] == "https://example.org/fixture"
    assert citation["event_date"] == "1967-10-17"
    assert citation["locators"] == ["section 1"]
    assert "score" not in citation
    assert calls == ["/api/v1/chat/completions"]


@pytest.mark.parametrize("mode,question,first", [
    ("dense", "What risks did departing troops pose?", "defence"),
    ("hybrid", "sports", "sports"),
])
def test_semantic_and_fused_candidates_reach_the_same_complete_chat_path(monkeypatch, mode, question, first):
    enable(monkeypatch, mode)
    evidence, calls = [], []
    with TestClient(create_app(provider_fixture(evidence, calls))) as client:
        assert client.get("/health").json()["mode"] == mode
        events = ask(client, question)
    assert evidence[0]["passage_id"] == first
    assert len({item["passage_id"] for item in evidence}) == len(evidence)
    assert next(event for event in events if event["type"] == "sources")["sources"] == evidence
    assert all("score" not in item for item in evidence)
    assert calls == ["/api/v1/embeddings", "/api/v1/chat/completions"]


def test_context_removes_heavy_overlap_and_fills_from_later_candidates(monkeypatch, fixed_corpus):
    enable(monkeypatch, "hybrid")
    artifact = json.loads(fixed_corpus.read_text())
    template = artifact["passages"][0]
    original = " ".join(f"word{number}" for number in range(80))
    texts = {"a-top": original, "b-overlap": original + " extra final sentence"}
    texts.update({f"unique-{number}": f"Independent topic {number}: " + " ".join(
        f"topic{number}term{word}" for word in range(60)) for number in range(8)})
    artifact["passages"] = [{**template, "id": identity, "text": text} for identity, text in texts.items()]
    artifact["vectors"] = [[1, 0, 0]] * len(texts)
    fixed_corpus.write_text(json.dumps(artifact))
    evidence, calls = [], []
    with TestClient(create_app(provider_fixture(evidence, calls))) as client:
        ask(client, "unmatched query")
    assert [item["passage_id"] for item in evidence] == ["a-top", "unique-0", "unique-1", "unique-2", "unique-3"]


def test_context_budget_skips_oversized_passage_without_truncating_evidence(monkeypatch, fixed_corpus):
    enable(monkeypatch, "dense")
    monkeypatch.setenv("RETRIEVAL_CONTEXT_TOKENS", "600")
    artifact = json.loads(fixed_corpus.read_text())
    artifact["passages"][0]["text"] = "oversized " * 5000
    fixed_corpus.write_text(json.dumps(artifact))
    evidence, calls = [], []
    with TestClient(create_app(provider_fixture(evidence, calls))) as client:
        ask(client, "unmatched query")
    assert evidence
    assert "defence" not in [item["passage_id"] for item in evidence]
    assert sum((len(json.dumps(item, ensure_ascii=False)) + 3) // 4 for item in evidence) <= 600
    originals = {item["id"]: item["text"] for item in artifact["passages"]}
    assert all(item["text"] == originals[item["passage_id"]] for item in evidence)


def test_local_diagnostics_explain_fusion_without_exposing_scores_to_visitors(monkeypatch):
    enable(monkeypatch, "hybrid")
    evidence, calls, diagnostics = [], [], []
    with TestClient(create_app(provider_fixture(evidence, calls), diagnostics_sink=diagnostics.append)) as client:
        events = ask(client, "sports")
    assert len(diagnostics) == 1
    trace = diagnostics[0]
    assert trace["original_query"] == trace["resolved_query"] == "sports"
    assert trace["mode"] == "hybrid"
    assert trace["config"]["rrf_constant"] == 60
    assert trace["candidates"]["bm25"][0]["passage_id"] == "sports"
    assert trace["candidates"]["bm25"][0]["rank"] == 1
    assert trace["candidates"]["dense"][-1]["passage_id"] == "sports"
    assert trace["candidates"]["dense"][-1]["rank"] == 5
    fused = trace["ranking"][0]
    assert fused["passage_id"] == "sports"
    # Literal worked-example result for one-based ranks 1 and 5, constant 60;
    # deliberately do not reimplement the fusion formula in this test.
    assert fused["ranking_score"] == pytest.approx(0.031778058007566206)
    assert len(trace["ranking"]) == 5
    assert trace["selected_passage_ids"] == [item["passage_id"] for item in evidence]
    assert trace["estimated_context_tokens"] <= 4000
    assert all(value >= 0 for value in trace["timings_ms"].values())
    assert {"embedding", "dense", "bm25", "fusion", "selection", "retrieval", "before_generation"} <= trace["timings_ms"].keys()
    assert all(event["type"] in {"delta", "sources", "done"} for event in events)
    assert "ranking_score" not in json.dumps(events)


def test_default_candidate_cap_and_context_limit_are_independent(monkeypatch, fixed_corpus):
    enable(monkeypatch, "hybrid")
    artifact = json.loads(fixed_corpus.read_text())
    template = artifact["passages"][0]
    artifact["passages"] = [{**template, "id": f"p{number:02}",
                             "text": f"needle distinct{number} evidence{number} topic{number} details{number} record{number}"}
                            for number in range(25)]
    artifact["vectors"] = [[1, 0, 0]] * 25
    fixed_corpus.write_text(json.dumps(artifact))
    evidence, calls, diagnostics = [], [], []
    with TestClient(create_app(provider_fixture(evidence, calls), diagnostics_sink=diagnostics.append)) as client:
        ask(client, "needle")
    assert len(evidence) == 5
    for candidates in diagnostics[0]["candidates"].values():
        assert len(candidates) == 20
        assert candidates[0]["rank"] == 1 and candidates[-1]["rank"] == 20
        assert candidates[-1]["passage_id"] == "p19"


def test_no_lexical_match_supplies_no_manufactured_evidence_or_default_logs(monkeypatch, caplog):
    enable(monkeypatch, "bm25")
    evidence, calls = [], []
    with TestClient(create_app(provider_fixture(evidence, calls))) as client:
        events = ask(client, "private-unmatched-query-84732")
    assert evidence == []
    assert all(event["type"] != "sources" for event in events)
    assert "private-unmatched-query-84732" not in caplog.text


@pytest.mark.parametrize("setting,value", [("RETRIEVAL_MODE", "unknown"), ("RETRIEVAL_CANDIDATES", "0"),
                                           ("RETRIEVAL_CONTEXT_TOKENS", "bad")])
def test_invalid_retrieval_configuration_fails_before_provider_work(monkeypatch, setting, value):
    enable(monkeypatch, "dense")
    monkeypatch.setenv(setting, value)

    def no_network(request):
        raise AssertionError("Invalid retrieval configuration reached a provider")

    with TestClient(create_app(httpx.MockTransport(no_network))) as client:
        assert client.get("/health").status_code == 503
        assert client.post("/chat", json={"question": "hello"},
                           headers={"Authorization": "Bearer test-access"}).status_code == 503

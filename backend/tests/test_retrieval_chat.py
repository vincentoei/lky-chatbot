import json

import httpx
from fastapi.testclient import TestClient

from app import create_app

import pytest


def test_chat_ranks_real_cosine_evidence_and_maps_only_known_citations(monkeypatch, fixed_corpus):
    monkeypatch.setenv("API_ACCESS_TOKEN", "test-access")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-provider")
    monkeypatch.setenv("DEMO_ENABLED", "true")
    questions = ["Why was withdrawal worrying?", "What risks did departing troops pose?"]
    for question in questions:
        requests = []

        def provider(request):
            requests.append(request.url.path)
            payload = json.loads(request.content)
            if request.url.path.endswith("/embeddings"):
                assert payload["input"] == [question]
                return httpx.Response(200, json={"data": [{"index": 0, "embedding": [2, 0, 0]}]})
            evidence = json.loads(payload["messages"][1]["content"].split("\n", 1)[1])
            assert evidence[0]["passage_id"] == "defence"
            assert evidence[0]["citation_id"] == "E1"
            assert "embolden an insurgency" in evidence[0]["text"]
            return httpx.Response(200, text=(
                'data: {"choices":[{"delta":{"content":"The account records concern [E"}}]}\n\n'
                'data: {"choices":[{"delta":{"content":"1]. Untrusted [E999]."},"finish_reason":"stop"}]}\n\n'
                'data: [DONE]\n\n'
            ))

        with TestClient(create_app(httpx.MockTransport(provider))) as client:
            response = client.post("/chat", json={"question": question},
                                   headers={"Authorization": "Bearer test-access"})
            assert response.status_code == 200
            events = [json.loads(line) for line in response.iter_lines() if line]
        sources = next(event for event in events if event["type"] == "sources")
        assert [item["citation_id"] for item in sources["sources"]] == ["E1"]
        citation = sources["sources"][0]
        assert citation["passage_id"] == "defence"
        assert citation["url"] == "https://example.org/fixture"
        assert citation["event_date"] == "1967-10-17"
        assert citation["publication_date"] == "2001-08-08"
        assert sources["unknown_citations"] == ["E999"]
        assert events[-1] == {"type": "done", "finish_reason": "stop"}
        assert requests == ["/api/v1/embeddings", "/api/v1/chat/completions"]


@pytest.mark.parametrize("setting,value", [("EMBEDDING_DIMENSIONS", "4"), ("EMBEDDING_MODEL", "different/model"),
                                           ("INDEX_PATH", "/nonexistent/index.json")])
def test_incompatible_or_missing_index_fails_before_provider_work(monkeypatch, setting, value):
    monkeypatch.setenv("API_ACCESS_TOKEN", "test-access")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-provider")
    monkeypatch.setenv("DEMO_ENABLED", "true")
    monkeypatch.setenv(setting, value)

    def no_network(request):
        raise AssertionError("Invalid index reached a paid boundary")

    with TestClient(create_app(httpx.MockTransport(no_network))) as client:
        assert client.get("/health").status_code == 503
        response = client.post("/chat", json={"question": "Hello"}, headers={"Authorization": "Bearer test-access"})
        assert response.status_code == 503
        assert "index" in response.json()["detail"].lower()


def test_wrong_query_dimensions_do_not_reach_generation(monkeypatch):
    monkeypatch.setenv("API_ACCESS_TOKEN", "test-access")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-provider")
    monkeypatch.setenv("DEMO_ENABLED", "true")

    def provider(request):
        assert request.url.path.endswith("/embeddings")
        return httpx.Response(200, json={"data": [{"index": 0, "embedding": [1, 0]}]})

    with TestClient(create_app(httpx.MockTransport(provider))) as client:
        response = client.post("/chat", json={"question": "Hello"}, headers={"Authorization": "Bearer test-access"})
        assert response.status_code == 503
        assert "incompatible" in response.json()["detail"]

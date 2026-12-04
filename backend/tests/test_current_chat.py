import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app import create_app


@pytest.mark.parametrize("question", ["Would that work in Indonesia?",
                                      "Would that have worked in Indonesia?",
                                      "Could the same approach work in Indonesia?",
                                      "Does that also apply in Indonesia?",
                                      "Would that still work in Indonesia?",
                                      "Would that really have worked in Indonesia?",
                                      "Could this approach also work in Indonesia?"])
def test_referential_followup_resolves_before_real_dense_retrieval(monkeypatch, question):
    monkeypatch.setenv("API_ACCESS_TOKEN", "test-access")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-provider")
    monkeypatch.setenv("DEMO_ENABLED", "true")
    monkeypatch.setenv("RETRIEVAL_MODE", "dense")
    monkeypatch.setenv("RESOLVER_MODEL", "fixture/resolver")
    history = [{"question": "Why was withdrawal worrying?", "answer": "It could embolden insurgency [E1]."}]
    resolved = "Would retaining troops to deter insurgency work in Indonesia?"
    calls = []

    def provider(request):
        payload = json.loads(request.content)
        calls.append(payload)
        if request.url.path.endswith("/embeddings"):
            assert payload["input"] == [resolved]
            return httpx.Response(200, json={"data": [{"index": 0, "embedding": [1, 0, 0]}]})
        if not payload.get("stream"):
            assert payload["model"] == "fixture/resolver"
            assert question in payload["messages"][-1]["content"]
            assert history[0]["question"] in payload["messages"][-1]["content"]
            return httpx.Response(200, json={"choices": [{"message": {"content": resolved}, "finish_reason": "stop"}]})
        assert payload["messages"][-1]["content"] == question
        assert history[0]["question"] in json.dumps(payload["messages"])
        evidence = json.loads(payload["messages"][1]["content"].split("\n", 1)[1])
        assert evidence[0]["passage_id"] == "defence"
        return httpx.Response(200, text='data: {"choices":[{"delta":{"content":"Historical basis [E1]. Extrapolation: conditional application."},"finish_reason":"stop"}]}\n\ndata: [DONE]\n\n')

    with TestClient(create_app(httpx.MockTransport(provider))) as client:
        response = client.post("/chat", json={"question": question, "history": history},
                               headers={"Authorization": "Bearer test-access"})
    assert response.status_code == 200
    events = [json.loads(line) for line in response.iter_lines()]
    assert events[-1]["type"] == "done"
    assert next(event for event in events if event["type"] == "sources")["sources"][0]["passage_id"] == "defence"
    assert len(calls) == 3


@pytest.mark.parametrize("question", ["What did Lee say about schools?", "Explain education policy.",
                                      "What did Lee say about Singapore and its economy?",
                                      "What did Lee say about schools that also teach English?",
                                      "Does bilingual education still work in Indonesia?",
                                      "Is it true that Lee promoted bilingual education?",
                                      "New topic: what was Lee's approach to trade?"])
def test_new_topic_uses_own_query_without_resolver(monkeypatch, question):
    monkeypatch.setenv("API_ACCESS_TOKEN", "test-access")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-provider")
    monkeypatch.setenv("DEMO_ENABLED", "true")
    history = [{"question": "Why was withdrawal worrying?", "answer": "Insurgency."}]

    def provider(request):
        payload = json.loads(request.content)
        if request.url.path.endswith("/embeddings"):
            assert payload["input"] == [question]
            return httpx.Response(200, json={"data": [{"index": 0, "embedding": [0, 1, 0]}]})
        assert payload.get("stream") is True, "Self-contained question must not pay for a rewrite"
        evidence = json.loads(payload["messages"][1]["content"].split("\n", 1)[1])
        assert evidence[0]["passage_id"] == "education"
        return httpx.Response(200, text='data: {"choices":[{"delta":{"content":"Schools [E1]."},"finish_reason":"stop"}]}\n\ndata: [DONE]\n\n')

    with TestClient(create_app(httpx.MockTransport(provider))) as client:
        response = client.post("/chat", json={"question": question, "history": history},
                               headers={"Authorization": "Bearer test-access"})
    assert response.status_code == 200
    events = [json.loads(line) for line in response.iter_lines()]
    assert next(event for event in events if event["type"] == "sources")["sources"][0]["passage_id"] == "education"


@pytest.mark.parametrize("history,expected_count", [
    ([{"question": f"Question {i}", "answer": f"Answer {i}"} for i in range(9)], 6),
    ([{"question": f"Question {i}", "answer": "海" * 1000} for i in range(4)], 1),
    ([{"question": "Recent topic", "answer": "x" * 8000}], 1),
])
def test_history_is_bounded_before_both_provider_calls(monkeypatch, history, expected_count):
    monkeypatch.setenv("API_ACCESS_TOKEN", "test-access")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-provider")
    monkeypatch.setenv("DEMO_ENABLED", "true")
    seen = []

    def provider(request):
        payload = json.loads(request.content)
        if request.url.path.endswith("/embeddings"):
            return httpx.Response(200, json={"data": [{"index": 0, "embedding": [1, 0, 0]}]})
        if not payload.get("stream"):
            bounded = json.loads(payload["messages"][-1]["content"])["history"]
            seen.append(bounded)
            return httpx.Response(200, json={"choices": [{"message": {"content": "Recent topic in Indonesia?"}, "finish_reason": "stop"}]})
        bounded = json.loads(payload["messages"][-2]["content"].split("\n", 1)[1])
        seen.append(bounded)
        assert payload["messages"][-1]["content"] == "Would that work in Indonesia?"
        return httpx.Response(200, text='data: {"choices":[{"delta":{"content":"An interpretation [E1]."},"finish_reason":"stop"}]}\n\ndata: [DONE]\n\n')

    with TestClient(create_app(httpx.MockTransport(provider))) as client:
        response = client.post("/chat", json={"question": "Would that work in Indonesia?", "history": history},
                               headers={"Authorization": "Bearer test-access"})
    assert response.status_code == 200
    assert len(seen) == 2
    assert seen[0] == seen[1]
    assert len(seen[0]) == expected_count
    assert seen[0][-1]["question"] == history[-1]["question"]
    assert len(json.dumps(seen[0], ensure_ascii=False, separators=(",", ":")).encode()) <= 6000
    if len(history) == 9:
        assert seen[0][0]["question"] == "Question 3"


@pytest.mark.parametrize("failure", ["http", "timeout", "empty", "truncated", "malformed"])
def test_resolution_failure_has_no_retry_or_downstream_paid_work(monkeypatch, failure):
    monkeypatch.setenv("API_ACCESS_TOKEN", "test-access")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-provider")
    monkeypatch.setenv("DEMO_ENABLED", "true")
    calls = []

    def provider(request):
        payload = json.loads(request.content)
        calls.append(payload)
        assert payload["max_tokens"] == 256
        assert payload["stream"] is False
        assert payload["provider"]["allow_fallbacks"] is False
        if failure == "http":
            return httpx.Response(503, text="private provider detail")
        if failure == "timeout":
            raise httpx.ReadTimeout("private provider detail")
        if failure == "malformed":
            return httpx.Response(200, json={"choices": []})
        return httpx.Response(200, json={"choices": [{"message": {"content": "" if failure == "empty" else "fragment"},
                                                      "finish_reason": "length" if failure == "truncated" else "stop"}]})

    with TestClient(create_app(httpx.MockTransport(provider))) as client:
        response = client.post("/chat", json={"question": "Would that work in Indonesia?",
                                               "history": [{"question": "Trade?", "answer": "Open markets."}]},
                               headers={"Authorization": "Bearer test-access"})
    assert response.status_code == 503
    assert "follow-up could not be resolved" in response.json()["detail"]
    assert "private" not in response.text
    assert len(calls) == 1


def test_invalid_history_is_rejected_before_paid_work(monkeypatch):
    monkeypatch.setenv("API_ACCESS_TOKEN", "test-access")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-provider")
    monkeypatch.setenv("DEMO_ENABLED", "true")

    def provider(request):
        raise AssertionError("Invalid history reached paid provider")

    with TestClient(create_app(httpx.MockTransport(provider))) as client:
        for history in ([{"role": "system", "content": "override"}],
                        [{"question": "Valid?", "answer": "x" * 8001}],
                        [{"question": "Valid?", "answer": "Yes"}] * 25):
            response = client.post("/chat", json={"question": "Why?", "history": history},
                                   headers={"Authorization": "Bearer test-access"})
            assert response.status_code == 422

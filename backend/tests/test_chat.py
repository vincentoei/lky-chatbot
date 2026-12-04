import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app import create_app


def generation_transport(provider):
    """Stub both paid boundaries while keeping retrieval real."""
    def route(request):
        if request.url.path.endswith("/embeddings"):
            return httpx.Response(200, json={"data": [{"index": 0, "embedding": [1, 0, 0]}]})
        return provider(request)
    return httpx.MockTransport(route)


@pytest.fixture
def enabled_demo(monkeypatch):
    monkeypatch.setenv("DEMO_ENABLED", "true")
    monkeypatch.setenv("API_ACCESS_TOKEN", "test-access")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-provider")


def test_question_streams_content_then_explicit_completion(enabled_demo):
    def provider(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        assert payload["model"] == "openai/gpt-5.4"
        assert payload["max_tokens"] == 1024
        assert payload["reasoning"] == {"effort": "low", "exclude": True}
        assert "temperature" not in payload
        assert request.headers["authorization"] == "Bearer test-provider"
        return httpx.Response(200, text=(
            ': OPENROUTER PROCESSING\n\n'
            'data: {"choices":[{"delta":{"content":"Build "}}]}\n\n'
            'data: {"choices":[{"delta":{"content":"institutions."}}]}\n\n'
            'data: {"choices":[{"delta":{},"finish_reason":"stop"}]}\n\n'
            'data: [DONE]\n\n'
        ))

    with TestClient(create_app(generation_transport(provider))) as client:
        with client.stream("POST", "/chat", json={"question": "What matters in governance?"},
                           headers={"Authorization": "Bearer test-access"}) as response:
            assert response.status_code == 200
            events = [json.loads(line) for line in response.iter_lines() if line]
    assert events == [
        {"type": "delta", "text": "Build "},
        {"type": "delta", "text": "institutions."},
        {"type": "done", "finish_reason": "stop"},
    ]


def test_invalid_requests_never_reach_provider(enabled_demo):
    def unexpected(request):
        raise AssertionError("Invalid input reached provider")

    with TestClient(create_app(httpx.MockTransport(unexpected))) as client:
        headers = {"Authorization": "Bearer test-access"}
        for body in ({"question": " "}, {"question": "x" * 2001},
                     {"question": 4}, {"question": "hello", "model": "expensive"}, {}):
            assert client.post("/chat", json=body, headers=headers).status_code == 422
        assert client.post("/chat", content=b"x" * 48001, headers=headers).status_code == 413
        assert client.post("/chat", content=b"{", headers=headers).status_code == 422


def test_demo_access_and_configuration_fail_closed(monkeypatch):
    def unexpected(request):
        raise AssertionError("Disabled demo reached provider")

    monkeypatch.delenv("API_ACCESS_TOKEN", raising=False)
    with TestClient(create_app(httpx.MockTransport(unexpected))) as client:
        assert client.post("/chat", json={"question": "Hello"}).status_code == 401
        monkeypatch.setenv("API_ACCESS_TOKEN", "test-access")
        headers = {"Authorization": "Bearer test-access"}
        assert client.post("/chat", json={"question": "Hello"}).status_code == 401
        monkeypatch.delenv("DEMO_ENABLED", raising=False)
        assert client.post("/chat", json={"question": "Hello"}, headers=headers).status_code == 503
        monkeypatch.setenv("DEMO_ENABLED", "true")
        monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
        response = client.post("/chat", json={"question": "Hello"}, headers=headers)
        assert response.status_code == 503
        assert "not configured" in response.json()["detail"]


def test_provider_failure_is_terminal_and_does_not_expose_details(enabled_demo):
    for status in (401, 402, 429, 500, 503):
        calls = []

        def provider(request):
            calls.append(request)
            return httpx.Response(status, text="private provider details")

        with TestClient(create_app(generation_transport(provider))) as client:
            response = client.post("/chat", json={"question": "Hello"},
                                   headers={"Authorization": "Bearer test-access"})
            events = [json.loads(line) for line in response.iter_lines() if line]
        assert [item["type"] for item in events] == ["error"]
        assert "private provider details" not in response.text
        assert len(calls) == (2 if status in (429, 503) else 1)


def test_interrupted_or_invalid_streams_never_complete_or_replay(enabled_demo):
    streams = [
        'data: {"choices":[{"delta":{"content":"Partial answer"}}]}\n\n',
        'data: {"choices":[{"delta":{"content":"Partial answer"}}]}\n\ndata: {"error":{"message":"private"}}\n\n',
        'data: {"choices":[{"delta":{"content":"Partial answer"}}]}\n\ndata: [DONE]\n\n',
        'data: {"choices":[{"delta":{"content":"Partial answer"}}]}\n\ndata: broken\n\n',
        'data: [DONE]\n\n',
        'data: ' + json.dumps({"choices": [{"delta": {"content": "x" * 8001}}]}) + '\n\n',
    ]
    for stream in streams:
        calls = []

        def provider(request):
            calls.append(request)
            return httpx.Response(200, text=stream)

        with TestClient(create_app(generation_transport(provider))) as client:
            response = client.post("/chat", json={"question": "Hello"},
                                   headers={"Authorization": "Bearer test-access"})
            events = [json.loads(line) for line in response.iter_lines() if line]
        assert events[-1]["type"] == "error"
        assert all(item["type"] != "done" for item in events)
        assert len(calls) == 1


def test_transient_connection_failure_retries_once_and_model_is_configurable(enabled_demo, monkeypatch):
    monkeypatch.setenv("OPENROUTER_MODEL", "configured/model")
    calls = []

    def provider(request):
        calls.append(request)
        assert json.loads(request.content)["model"] == "configured/model"
        if len(calls) == 1:
            raise httpx.ConnectError("private detail")
        return httpx.Response(200, text=(
            'data: {"choices":[{"delta":{"content":"An interpretation."},"finish_reason":"length"}]}\n\n'
            'data: [DONE]\n\n'
        ))

    with TestClient(create_app(generation_transport(provider))) as client:
        response = client.post("/chat", json={"question": "Hello"},
                               headers={"Authorization": "Bearer test-access"})
        events = [json.loads(line) for line in response.iter_lines() if line]
    assert events[-1] == {"type": "done", "finish_reason": "length"}
    assert len(calls) == 2


def test_malformed_access_header_is_rejected_without_provider_work(monkeypatch):
    monkeypatch.setenv("API_ACCESS_TOKEN", "test-access")

    def unexpected(request):
        raise AssertionError("Invalid access reached provider")

    with TestClient(create_app(httpx.MockTransport(unexpected))) as client:
        response = client.post("/chat", json={"question": "Hello"},
                               headers=[(b"Authorization", b"Bearer \xff")])
    assert response.status_code == 401


def test_health_reports_configured_generator_without_provider_work(monkeypatch):
    monkeypatch.setenv("VERCEL_ENV", "preview")
    monkeypatch.setenv("OPENROUTER_MODEL", "configured/model")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)

    def unexpected(request):
        raise AssertionError("Process health reached provider")

    with TestClient(create_app(httpx.MockTransport(unexpected))) as client:
        response = client.get("/health")
        assert response.status_code == 200
        metadata = response.json()
        assert metadata["status"] == "ok"
        assert metadata["mode"] == "dense"
        assert metadata["generator"] == "configured/model"
        assert metadata["environment"] == "preview"
        assert metadata["index"]["passages"] == 5

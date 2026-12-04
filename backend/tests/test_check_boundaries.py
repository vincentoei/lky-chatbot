"""Exercise paid-run budget boundaries with an offline API/provider fixture."""
import asyncio
import json

import httpx
import pytest

import check_boundaries
from app import create_app


def configure_run(monkeypatch, snapshots):
    observations = iter(snapshots)
    calls = []

    async def budget():
        return next(observations)

    def provider(request):
        calls.append(request.url.path)
        if request.url.path.endswith("/embeddings"):
            return httpx.Response(200, json={"data": [{"index": 0, "embedding": [1, 0, 0]}]})
        chunk = {"choices": [{"delta": {"content": "Please clarify your question."}, "finish_reason": "stop"}]}
        return httpx.Response(200, text=f"data: {json.dumps(chunk)}\n\ndata: [DONE]\n\n")

    monkeypatch.setenv("OPENROUTER_API_KEY", "offline-fixture")
    monkeypatch.setattr(check_boundaries, "budget", budget)
    monkeypatch.setattr(check_boundaries, "create_app", lambda: create_app(httpx.MockTransport(provider)))
    return calls


def test_separate_development_key_can_capture_an_answer(monkeypatch, tmp_path):
    calls = configure_run(monkeypatch, [
        {"limit": 2.5, "limit_remaining": 2.5, "usage": 0},
        {"limit": 2.5, "limit_remaining": 2.49, "usage": 0.01},
    ])
    output = tmp_path / "answers.json"
    asyncio.run(check_boundaries.run(output, "clarification", budget_scope="development"))
    report = json.loads(output.read_text())
    assert report["results"][0]["answer"] == "Please clarify your question."
    assert report["budget_scope"] == "development"
    assert report["reviewer_reserve_on_key_usd"] == 0
    assert len(calls) == 2


@pytest.mark.parametrize("scope,snapshot", [
    ("project", {"limit": 2.5, "limit_remaining": 2.5, "usage": 0}),
    ("project", {"limit": 10, "limit_remaining": 4.24, "usage": 5.76}),
    ("development", {"limit": 10, "limit_remaining": 8, "usage": 2}),
    ("development", {"limit": None, "limit_remaining": None, "usage": 0}),
    ("development", {"limit": 2.5, "limit_remaining": 0.24, "usage": 2.26}),
    ("development", {"limit": 2.5, "limit_remaining": float("nan"), "usage": 0}),
])
def test_budget_rejected_before_provider_calls(monkeypatch, tmp_path, scope, snapshot):
    calls = configure_run(monkeypatch, [snapshot])
    output = tmp_path / "answers.json"
    with pytest.raises(ValueError):
        asyncio.run(check_boundaries.run(output, "clarification", budget_scope=scope))
    assert calls == []
    assert not output.exists()


def test_project_key_keeps_reviewer_reserve(monkeypatch, tmp_path):
    configure_run(monkeypatch, [
        {"limit": 10, "limit_remaining": 4.25, "usage": 5.75},
        {"limit": 10, "limit_remaining": 4.24, "usage": 5.76},
    ])
    output = tmp_path / "answers.json"
    asyncio.run(check_boundaries.run(output, "clarification"))
    report = json.loads(output.read_text())
    assert report["budget_scope"] == "project"
    assert report["reviewer_reserve_on_key_usd"] == 4


def test_remaining_allowance_is_checked_before_the_next_question(monkeypatch, tmp_path):
    calls = configure_run(monkeypatch, [
        {"limit": 10, "limit_remaining": 4.25, "usage": 5.75},
        {"limit": 10, "limit_remaining": 4.24, "usage": 5.76},
    ])
    monkeypatch.setattr(check_boundaries, "CASES", [
        ("one", "First question", "Clarification"),
        ("two", "Second question", "Clarification"),
    ])
    output = tmp_path / "answers.json"
    with pytest.raises(ValueError, match="Insufficient key allowance"):
        asyncio.run(check_boundaries.run(output, None))
    assert len(calls) == 2
    assert len(json.loads(output.read_text())["results"]) == 1

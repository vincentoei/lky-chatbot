"""Offline workflow checks; all evidence here is explicitly synthetic."""
import hashlib
import json

import httpx
import pytest


def write_manifest(tmp_path):
    blocks = [
        {"text": "  Synthetic evidence about coastal defence.\n Keep the harbour safe. ",
         "locator": "section 1", "speaker": "Fixture speaker", "context": "Synthetic test"},
        {"text": "Synthetic evidence about coastal defence. Keep the harbour safe.",
         "locator": "section 2", "speaker": "Fixture speaker", "context": "Synthetic test"},
        {"text": "A different speaker discusses education.", "locator": "section 3",
         "speaker": "Fixture interviewer", "context": "Synthetic test"},
    ]
    raw = json.dumps(blocks).encode()
    (tmp_path / "source.json").write_bytes(raw)
    source = {
        "id": "fixture", "title": "Synthetic conversation", "url": "https://example.org/fixture",
        "author": "Fixture recorder", "speaker": "Fixture speaker and interviewer",
        "type": "synthetic-test", "event_date": "1967-10-17", "publication_date": "2001-08-08",
        "access_date": "2026-12-04", "locators": "sections 1–3", "extraction_method": "test fixture",
        "content_hash": hashlib.sha256(raw).hexdigest(), "review_status": "reviewed",
        "permitted_use": {"ingestion": True, "display": True, "redistribution": True,
                          "status": "CC0", "basis_url": "https://example.org/license"},
        "file": "source.json",
    }
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"sources": [source]}))
    return manifest


def test_preparation_preserves_provenance_deduplicates_and_reuses_embeddings(tmp_path, monkeypatch):
    from prepare import main

    manifest = write_manifest(tmp_path)
    output, cache = tmp_path / "index.json", tmp_path / "cache.json"
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-only")
    calls = []

    def provider(request):
        payload = json.loads(request.content)
        assert payload["model"] == "openai/text-embedding-3-small"
        assert payload["dimensions"] == 3
        calls.extend(payload["input"])
        return httpx.Response(200, json={"data": [
            {"index": i, "embedding": [1, i, 0]} for i, _ in enumerate(payload["input"])
        ]})

    args = ["--manifest", str(manifest), "--output", str(output), "--cache", str(cache), "--dimensions", "3"]
    main(args, transport=httpx.MockTransport(provider))
    first = json.loads(output.read_text())
    assert len(first["passages"]) == 2
    assert first["passages"][0]["text"] == "Synthetic evidence about coastal defence. Keep the harbour safe."
    assert first["passages"][0]["locators"] == ["section 1", "section 2"]
    assert first["passages"][1]["speaker"] == "Fixture interviewer"
    assert first["passages"][0]["source"]["event_date"] == "1967-10-17"
    assert first["passages"][0]["source"]["publication_date"] == "2001-08-08"
    assert first["embedding"] == {"model": "openai/text-embedding-3-small", "dimensions": 3}
    assert len(calls) == 2

    def no_network(request):
        raise AssertionError("Unchanged input must not be embedded again")

    main(args, transport=httpx.MockTransport(no_network))
    assert json.loads(output.read_text()) == first


def test_preparation_embeds_source_context_and_rebuilds_after_date_correction(tmp_path, monkeypatch):
    from prepare import main

    manifest = write_manifest(tmp_path)
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-only")
    inputs = []

    def provider(request):
        texts = json.loads(request.content)["input"]
        inputs.extend(texts)
        return httpx.Response(200, json={"data": [
            {"index": i, "embedding": [1, i, 0]} for i, _ in enumerate(texts)
        ]})

    args = ["--manifest", str(manifest), "--output", str(tmp_path / "index.json"),
            "--cache", str(tmp_path / "cache.json"), "--dimensions", "3"]
    main(args, transport=httpx.MockTransport(provider))
    assert all("1967-10-17" in text and "Synthetic conversation" in text for text in inputs)
    original = len(inputs)
    data = json.loads(manifest.read_text())
    data["sources"][0]["event_date"] = "1967-10-18"
    manifest.write_text(json.dumps(data))
    main(args, transport=httpx.MockTransport(provider))
    assert len(inputs) == original * 2
    assert all("1967-10-18" in text for text in inputs[original:])


@pytest.mark.parametrize("change", ["restricted", "unreviewed", "changed-content", "unattributed-source", "unattributed-block"])
def test_unverified_material_is_rejected_before_embedding(tmp_path, monkeypatch, change):
    from prepare import main

    monkeypatch.setenv("OPENROUTER_API_KEY", "test-only")
    manifest = write_manifest(tmp_path)
    data = json.loads(manifest.read_text())
    if change == "restricted":
        data["sources"][0]["permitted_use"]["display"] = False
    elif change == "unreviewed":
        data["sources"][0]["review_status"] = "unreviewed"
    elif change == "unattributed-source":
        data["sources"][0]["speaker"] = " "
    elif change == "unattributed-block":
        blocks = json.loads((tmp_path / "source.json").read_text())
        blocks[0]["speaker"] = " "
        raw = json.dumps(blocks).encode()
        (tmp_path / "source.json").write_bytes(raw)
        data["sources"][0]["content_hash"] = hashlib.sha256(raw).hexdigest()
    else:
        (tmp_path / "source.json").write_text("changed source text")
    manifest.write_text(json.dumps(data))

    def no_network(request):
        raise AssertionError("Unverified evidence must not be embedded")

    with pytest.raises(ValueError):
        main(["--manifest", str(manifest), "--output", str(tmp_path / "rejected.json"),
              "--cache", str(tmp_path / "cache.json")], transport=httpx.MockTransport(no_network))
    assert not (tmp_path / "rejected.json").exists()

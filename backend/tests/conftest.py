import json

import pytest

from tests.test_prepare import write_manifest


@pytest.fixture(autouse=True)
def fixed_corpus(tmp_path, monkeypatch):
    manifest = write_manifest(tmp_path)
    source = json.loads(manifest.read_text())["sources"][0]
    passages = []
    for identity, text in [
        ("defence", "Synthetic account: the speaker worried withdrawal would embolden an insurgency."),
        ("education", "Synthetic account: the speaker discussed schools."),
        ("trade", "Synthetic account: the speaker discussed trade."),
        ("housing", "Synthetic account: the speaker discussed housing."),
        ("sports", "Synthetic account: the speaker discussed sports."),
    ]:
        passages.append({"id": identity, "text": text, "locators": ["section 1"],
                         "speaker": "Fixture speaker", "context": "Synthetic test, not historical evidence",
                         "source": source, "approximate_tokens": 25})
    path = tmp_path / "index.json"
    path.write_text(json.dumps({"version": 1, "embedding": {"model": "openai/text-embedding-3-small", "dimensions": 3},
                               "passages": passages, "vectors": [[10, 0, 0], [9, 9, 0], [0, 1, 1], [0, 0, 1], [-1, 0, 0]]}))
    monkeypatch.setenv("INDEX_PATH", str(path))
    monkeypatch.setenv("EMBEDDING_DIMENSIONS", "3")
    return path

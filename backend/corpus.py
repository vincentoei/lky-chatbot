"""Read-only evidence artifacts and exact dense cosine retrieval."""
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import httpx
from pydantic import BaseModel, ConfigDict, Field

DEFAULT_EMBEDDING_MODEL = "openai/text-embedding-3-small"
DEFAULT_DIMENSIONS = 1536


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PermittedUse(Record):
    ingestion: bool
    display: bool
    redistribution: bool
    status: str
    basis_url: str


class Source(Record):
    id: str
    title: str
    url: str
    author: str
    speaker: str
    type: str
    event_date: str | None
    publication_date: str | None
    access_date: str
    locators: str
    extraction_method: str
    content_hash: str
    review_status: str
    permitted_use: PermittedUse
    file: str

    def require_permitted(self) -> None:
        use = self.permitted_use
        if not all(value.strip() for value in (self.author, self.speaker, self.title, self.locators)):
            raise ValueError(f"Source {self.id}: attributable author, speaker, title and locators required")
        if self.review_status != "reviewed" or not all((use.ingestion, use.display, use.redistribution)):
            raise ValueError(f"Source {self.id}: reviewed ingestion, display and redistribution permission required")
        if not self.url.startswith("https://") or not use.basis_url.startswith("https://"):
            raise ValueError(f"Source {self.id}: HTTPS provenance and permission URLs required")


class Block(Record):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    text: str
    locator: str = Field(min_length=1)
    speaker: str = Field(min_length=1)
    context: str = Field(min_length=1)


class EmbeddingConfig(Record):
    model: str = DEFAULT_EMBEDDING_MODEL
    dimensions: int = Field(default=DEFAULT_DIMENSIONS, ge=1, le=3072)


class Passage(Record):
    id: str
    text: str
    locators: list[str]
    speaker: str
    context: str
    source: Source
    approximate_tokens: int


class Artifact(Record):
    version: int = 1
    embedding: EmbeddingConfig
    passages: list[Passage]
    vectors: list[list[float]]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def normalized(vector: list[float], dimensions: int) -> list[float]:
    if len(vector) != dimensions or not all(math.isfinite(value) for value in vector):
        raise ValueError(f"Embedding incompatible: expected {dimensions} finite dimensions")
    length = math.sqrt(sum(value * value for value in vector))
    if not math.isfinite(length) or length == 0:
        raise ValueError("Embedding incompatible: zero or invalid vector")
    return [value / length for value in vector]


async def embed(texts: list[str], config: EmbeddingConfig, key: str,
                transport: httpx.AsyncBaseTransport | None = None) -> list[list[float]]:
    if not key:
        raise ValueError("OPENROUTER_API_KEY is required for uncached embeddings")
    async with httpx.AsyncClient(transport=transport, timeout=15) as client:
        response = await client.post(
            "https://openrouter.ai/api/v1/embeddings",
            headers={"Authorization": f"Bearer {key}"},
            json={"model": config.model, "dimensions": config.dimensions,
                  "input": texts, "encoding_format": "float", "provider": {"allow_fallbacks": False}},
        )
        response.raise_for_status()
        data = response.json()["data"]
    if len(data) != len(texts) or sorted(item["index"] for item in data) != list(range(len(texts))):
        raise ValueError("Embedding response has missing or duplicate positions")
    return [normalized(item["embedding"], config.dimensions) for item in sorted(data, key=lambda item: item["index"])]


class DenseIndex:
    def __init__(self, path: Path, config: EmbeddingConfig):
        raw = path.read_bytes()
        artifact = Artifact.model_validate_json(raw)
        if artifact.version != 1 or artifact.embedding != config:
            raise ValueError(f"Index embedding configuration incompatible; rebuild for {config.model}/{config.dimensions}")
        if not artifact.passages or len(artifact.passages) != len(artifact.vectors):
            raise ValueError("Index must contain matching passages and vectors")
        ids = [passage.id for passage in artifact.passages]
        if len(set(ids)) != len(ids):
            raise ValueError("Index has duplicate passage identities")
        for passage in artifact.passages:
            passage.source.require_permitted()
        self.passages = artifact.passages
        self.vectors = [normalized(vector, config.dimensions) for vector in artifact.vectors]
        self.config = config
        self.bytes = len(raw)
        self.sha256 = digest(raw)

    def search(self, query: list[float], limit: int = 4) -> list[tuple[Passage, float]]:
        unit = normalized(query, self.config.dimensions)
        scores = [sum(a * b for a, b in zip(unit, vector, strict=True)) for vector in self.vectors]
        ranks = sorted(range(len(scores)), key=lambda i: (-scores[i], self.passages[i].id))[:limit]
        return [(self.passages[i], scores[i]) for i in ranks]

    def metadata(self) -> dict[str, Any]:
        return {"sha256": self.sha256, "bytes": self.bytes, "passages": len(self.passages),
                "embedding": self.config.model_dump()}

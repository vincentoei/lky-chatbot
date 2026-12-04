"""Lexical and semantic retrieval over the same read-only evidence passages."""
from collections import Counter
from dataclasses import dataclass
import math
import json
import os
import re
import time
from typing import Any, Literal

from pydantic import Field

from corpus import DenseIndex, Passage, Record


class RetrievalConfig(Record):
    mode: Literal["dense", "bm25", "hybrid"] = "dense"
    candidate_limit: int = Field(default=20, ge=1, le=100)
    rrf_constant: int = Field(default=60, ge=1, le=1000)
    context_passages: int = Field(default=5, ge=1, le=20)
    context_tokens: int = Field(default=4000, ge=100, le=16000)
    overlap_threshold: float = Field(default=0.8, gt=0, le=1)

    @classmethod
    def from_env(cls) -> "RetrievalConfig":
        return cls.model_validate({
            "mode": os.getenv("RETRIEVAL_MODE", "dense"),
            "candidate_limit": os.getenv("RETRIEVAL_CANDIDATES", "20"),
            "rrf_constant": os.getenv("RETRIEVAL_RRF_CONSTANT", "60"),
            "context_passages": os.getenv("RETRIEVAL_CONTEXT_PASSAGES", "5"),
            "context_tokens": os.getenv("RETRIEVAL_CONTEXT_TOKENS", "4000"),
            "overlap_threshold": os.getenv("RETRIEVAL_OVERLAP_THRESHOLD", "0.8"),
        })


def terms(text: str) -> list[str]:
    return re.findall(r"\w+", text.casefold())


def evidence_item(passage: Passage, position: int) -> dict[str, Any]:
    source = passage.source
    return {"citation_id": f"E{position}", "passage_id": passage.id,
            "source_id": source.id, "title": source.title, "url": source.url,
            "author": source.author, "speaker": passage.speaker, "type": source.type,
            "event_date": source.event_date, "publication_date": source.publication_date,
            "locators": passage.locators, "context": passage.context,
            "text": passage.text, "permitted_use": source.permitted_use.model_dump()}


def shingles(text: str) -> set[tuple[str, ...]]:
    words = terms(text)
    width = min(5, len(words))
    return {tuple(words[start:start + width]) for start in range(len(words) - width + 1)}


@dataclass
class RetrievalResult:
    passages: list[Passage]
    diagnostics: dict[str, Any]


class EvidenceRetriever:
    def __init__(self, index: DenseIndex, config: RetrievalConfig):
        self.index = index
        self.config = config
        # The artifact's passage text is the lexical corpus. No source documents
        # are downloaded or embedded at startup or during lexical requests.
        self.documents = [Counter(terms(passage.text)) for passage in index.passages]
        self.lengths = [sum(document.values()) for document in self.documents]
        self.average_length = sum(self.lengths) / len(self.lengths) or 1
        frequency: Counter[str] = Counter()
        for document in self.documents:
            frequency.update(document.keys())
        count = len(self.documents)
        self.idf = {term: math.log(1 + (count - seen + 0.5) / (seen + 0.5))
                    for term, seen in frequency.items()}
        self.overlap_terms = {passage.id: shingles(passage.text) for passage in index.passages}

    def lexical(self, question: str) -> list[tuple[Passage, float]]:
        query_terms = sorted(set(terms(question)))
        scores = []
        # BM25 with positive Robertson IDF, k1=1.5 and b=0.75.
        for position, document in enumerate(self.documents):
            length_factor = 1.5 * (0.25 + 0.75 * self.lengths[position] / self.average_length)
            score = sum(self.idf[term] * document[term] * 2.5 / (document[term] + length_factor)
                        for term in query_terms if document[term])
            if score > 0:
                scores.append((self.index.passages[position], score))
        return sorted(scores, key=lambda item: (-item[1], item[0].id))[:self.config.candidate_limit]

    def search(self, question: str, vector: list[float] | None) -> RetrievalResult:
        started = time.perf_counter()
        timings = {"bm25": 0.0, "dense": 0.0, "fusion": 0.0}
        ranked: dict[str, list[tuple[Passage, float]]] = {}
        if self.config.mode != "dense":
            stage = time.perf_counter()
            ranked["bm25"] = self.lexical(question)
            timings["bm25"] = (time.perf_counter() - stage) * 1000
        if self.config.mode != "bm25":
            if vector is None:
                raise ValueError("Dense retrieval requires a query embedding")
            stage = time.perf_counter()
            ranked["dense"] = self.index.search(vector, self.config.candidate_limit)
            timings["dense"] = (time.perf_counter() - stage) * 1000
        if self.config.mode == "hybrid":
            stage = time.perf_counter()
            scores: dict[str, float] = {}
            passages: dict[str, Passage] = {}
            for candidates in ranked.values():
                for rank, (passage, _) in enumerate(candidates, 1):
                    passages[passage.id] = passage
                    scores[passage.id] = scores.get(passage.id, 0) + 1 / (self.config.rrf_constant + rank)
            matches = [(passages[identity], scores[identity])
                       for identity in sorted(scores, key=lambda identity: (-scores[identity], identity))]
            timings["fusion"] = (time.perf_counter() - stage) * 1000
        else:
            matches = ranked[self.config.mode]
        stage = time.perf_counter()
        selected: list[Passage] = []
        context: list[dict[str, Any]] = []
        skipped: list[dict[str, str]] = []
        used_tokens = 0
        for passage, _ in matches:
            tokens = self.overlap_terms[passage.id]
            if any(len(tokens & self.overlap_terms[other.id]) / min(len(tokens), len(self.overlap_terms[other.id]))
                   >= self.config.overlap_threshold for other in selected):
                skipped.append({"passage_id": passage.id, "reason": "overlap"})
                continue
            # Include metadata and JSON overhead in the same approximate
            # characters/4 estimate used for offline passages. Never truncate
            # a passage away from its speaker, qualifications or provenance.
            item = evidence_item(passage, len(selected) + 1)
            cost = (len(json.dumps([*context, item], ensure_ascii=False)) + 3) // 4
            if cost > self.config.context_tokens:
                skipped.append({"passage_id": passage.id, "reason": "token_budget"})
                continue
            selected.append(passage)
            context.append(item)
            used_tokens = cost
            if len(selected) == self.config.context_passages:
                break
        timings["selection"] = (time.perf_counter() - stage) * 1000
        timings["retrieval"] = (time.perf_counter() - started) * 1000
        return RetrievalResult(selected, {
            "original_query": question, "resolved_query": question,
            "mode": self.config.mode, "config": self.config.model_dump(), "index_sha256": self.index.sha256,
            "score_meaning": "ranking only; not evidence confidence or a relevance guarantee",
            "candidates": {method: [{"passage_id": passage.id, "rank": rank, "ranking_score": score}
                                    for rank, (passage, score) in enumerate(candidates, 1)]
                           for method, candidates in ranked.items()},
            "ranking": [{"passage_id": passage.id, "rank": rank, "ranking_score": score}
                        for rank, (passage, score) in enumerate(matches, 1)],
            "selected_passage_ids": [passage.id for passage in selected],
            "estimated_context_tokens": used_tokens, "skipped": skipped, "timings_ms": timings,
        })

"""Offline dense/BM25/hybrid comparison with fixed questions and cached query vectors.

No provider calls or answer-quality claims. Reports known-support hit/MRR at five
after the same context selection used by the chat API, plus full ranking traces.
"""
import argparse
import json
import math
from pathlib import Path
import statistics
import time
from typing import Any

from benchmark_corpus import QueryVectors, ReviewedCase
from corpus import DenseIndex, digest, normalized
from prepare import save_json
from retrieval import EvidenceRetriever, RetrievalConfig


def compare(index_path: Path, cases: list[ReviewedCase], queries: QueryVectors,
            configs: list[RetrievalConfig], repeat: int) -> dict[str, Any]:
    if queries.questions != [case.question for case in cases] or len(queries.vectors) != len(cases):
        raise ValueError("Cached vectors must match the reviewed questions in order")
    vectors = [normalized(vector, queries.embedding.dimensions) for vector in queries.vectors]
    started = time.perf_counter()
    index = DenseIndex(index_path, queries.embedding)
    load_ms = (time.perf_counter() - started) * 1000
    source_ids = {passage.source.id for passage in index.passages}
    passage_sources = {passage.id: passage.source.id for passage in index.passages}
    passage_labels = all(case.relevant_passage_ids for case in cases)
    if any(case.relevant_passage_ids for case in cases) and not passage_labels:
        raise ValueError("Do not mix source and passage relevance units")
    for case in cases:
        if any(identity not in passage_sources or passage_sources[identity] not in case.relevant_source_ids
               for identity in case.relevant_passage_ids):
            raise ValueError("Relevant passage must exist and belong to a labeled source")
    if any(not source_ids.intersection(case.relevant_source_ids) for case in cases):
        raise ValueError("Each eligible case must have a known relevant source in this corpus snapshot")
    modes = {}
    for config in configs:
        started = time.perf_counter()
        retriever = EvidenceRetriever(index, config)
        build_ms = (time.perf_counter() - started) * 1000
        rows: list[dict[str, Any]] = []
        timings = []
        for case, vector in zip(cases, vectors, strict=True):
            result = retriever.search(case.question, vector if config.mode != "bm25" else None)
            for _ in range(repeat):
                started = time.perf_counter()
                retriever.search(case.question, vector if config.mode != "bm25" else None)
                timings.append((time.perf_counter() - started) * 1000)
            ranks = [rank for rank, passage in enumerate(result.passages[:5], 1)
                     if (passage.id in case.relevant_passage_ids if passage_labels
                         else passage.source.id in case.relevant_source_ids)]
            rows.append({"id": case.id, "cohort": case.cohort,
                         "relevant_sources_present": sorted(source_ids.intersection(case.relevant_source_ids)),
                         "ranked_sources": [passage.source.id for passage in result.passages],
                         "ranked_passages": [passage.id for passage in result.passages],
                         "hit_at_5": bool(ranks), "reciprocal_rank_at_5": 1 / ranks[0] if ranks else 0,
                         "diagnostics": result.diagnostics})
        modes[config.mode] = {
            "config": config.model_dump(), "lexical_build_ms": build_ms,
            "retrieval_median_ms": statistics.median(timings),
            "retrieval_p95_ms": sorted(timings)[math.ceil(len(timings) * 0.95) - 1],
            ("hit_at_5" if passage_labels else "source_hit_at_5"): sum(row["hit_at_5"] for row in rows) / len(rows),
            ("mrr_at_5" if passage_labels else "source_mrr_at_5"): sum(row["reciprocal_rank_at_5"] for row in rows) / len(rows),
            "misses": [row["id"] for row in rows if not row["hit_at_5"]], "cases": rows,
        }
    return {"kind": "retrieval comparison; known-support labels, not exhaustive recall or answer support",
            "relevance_unit": "passage" if passage_labels else "source",
            "rank_scope": "first five selected context passages; MRR truncated at five, zero for a miss",
            "measurement_scope": "local warm retrieval and context selection; cached embeddings; no network, generation or deployment cold start",
            "network_calls": 0, "eligible_cases": len(cases), "index": index.metadata(), "load_ms": load_ms,
            "timing_repetitions_per_case": repeat, "modes": modes}


def main(argv: list[str] | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, default=Path(__file__).parent / "data/index.json")
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--query-vectors", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--modes", nargs="+", choices=["dense", "bm25", "hybrid"], default=["dense", "bm25", "hybrid"])
    parser.add_argument("--repeat", type=int, default=25)
    args = parser.parse_args(argv)
    if not 1 <= args.repeat <= 200:
        parser.error("Use 1–200 timing repetitions")
    cases = [ReviewedCase.model_validate(row) for row in json.loads(args.cases.read_text())]
    if not cases or len({case.id for case in cases}) != len(cases) or any(not case.question.strip() for case in cases):
        raise ValueError("Reviewed cases must have distinct IDs and nonempty questions")
    queries = QueryVectors.model_validate_json(args.query_vectors.read_bytes())
    defaults = RetrievalConfig.from_env().model_dump()
    configs = [RetrievalConfig.model_validate({**defaults, "mode": mode}) for mode in dict.fromkeys(args.modes)]
    report = compare(args.index, cases, queries, configs, args.repeat)
    report.update(cases_sha256=digest(args.cases.read_bytes()), query_vectors_sha256=digest(args.query_vectors.read_bytes()))
    save_json(args.output, report)
    print(json.dumps({"output": str(args.output), "eligible_cases": report["eligible_cases"],
                      "index_sha256": report["index"]["sha256"],
                      "modes": {mode: {key: value for key, value in row.items() if key != "cases"}
                                for mode, row in report["modes"].items()}}))
    return report


if __name__ == "__main__":
    main()

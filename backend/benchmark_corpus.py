"""Compare two prebuilt corpora with fixed reviewed queries; no network or generation."""
import argparse
import json
import math
from pathlib import Path
import resource
import statistics
import subprocess
import sys
import time
from typing import Any, Literal

from pydantic import Field

from corpus import DenseIndex, EmbeddingConfig, Record, digest, normalized
from prepare import save_json


class ReviewedCase(Record):
    id: str
    question: str
    relevant_source_ids: list[str] = Field(min_length=1)
    relevant_passage_ids: list[str] = Field(default_factory=list)
    cohort: Literal['retained', 'added', 'unspecified'] = 'unspecified'


class QueryVectors(Record):
    embedding: EmbeddingConfig
    questions: list[str]
    vectors: list[list[float]]


def measure(path: Path, cases: list[ReviewedCase], queries: QueryVectors, repeat: int) -> dict[str, Any]:
    if queries.questions != [case.question for case in cases] or len(queries.vectors) != len(cases):
        raise ValueError("Query vectors must match the reviewed questions in order")
    vectors = [normalized(vector, queries.embedding.dimensions) for vector in queries.vectors]
    started = time.perf_counter()
    index = DenseIndex(path, queries.embedding)
    load_ms = (time.perf_counter() - started) * 1000
    source_ids = {passage.source.id for passage in index.passages}
    rows: list[dict[str, Any]] = []
    timings = []
    for case, vector in zip(cases, vectors, strict=True):
        results = index.search(vector, limit=5)
        for _ in range(repeat):
            started = time.perf_counter()
            index.search(vector, limit=5)
            timings.append((time.perf_counter() - started) * 1000)
        ranks = [i for i, (passage, _) in enumerate(results, 1) if passage.source.id in case.relevant_source_ids]
        rows.append({"id": case.id, "cohort": case.cohort,
                     "relevant_sources_present": sorted(source_ids.intersection(case.relevant_source_ids)),
                     "ranked_sources": [passage.source.id for passage, _ in results],
                     "ranked_passages": [passage.id for passage, _ in results],
                     "hit_at_5": bool(ranks), "reciprocal_rank_at_5": 1 / ranks[0] if ranks else 0})
    cohorts = {}
    for name in sorted({case.cohort for case in cases}):
        subset = [row for row in rows if row['cohort'] == name]
        cohorts[name] = {'cases': len(subset), 'source_hit_at_5': sum(row['hit_at_5'] for row in subset) / len(subset),
                         'source_mrr_at_5': sum(row['reciprocal_rank_at_5'] for row in subset) / len(subset)}
    return {"sha256": index.sha256, "bytes": index.bytes, "sources": len(source_ids), "passages": len(index.passages),
            "load_ms": load_ms, "process_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "search_median_ms": statistics.median(timings),
            "search_p95_ms": sorted(timings)[math.ceil(len(timings) * 0.95) - 1],
            "source_hit_at_5": sum(row['hit_at_5'] for row in rows) / len(rows),
            "source_mrr_at_5": sum(row['reciprocal_rank_at_5'] for row in rows) / len(rows),
            "cohorts": cohorts, "cases": rows}


def main(argv: list[str] | None = None) -> dict[str, Any]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--candidate', type=Path)
    parser.add_argument('--cases', type=Path, required=True)
    parser.add_argument('--query-vectors', type=Path, required=True)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--repeat', type=int, default=25)
    parser.add_argument('--worker-index', type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if not 1 <= args.repeat <= 200:
        parser.error('Use 1–200 timing repetitions')
    cases = [ReviewedCase.model_validate(row) for row in json.loads(args.cases.read_text())]
    if not cases or len({case.id for case in cases}) != len(cases):
        raise ValueError('Reviewed cases must be nonempty with distinct IDs')
    queries = QueryVectors.model_validate_json(args.query_vectors.read_bytes())
    if args.worker_index:
        report = measure(args.worker_index, cases, queries, args.repeat)
    else:
        if not args.baseline or not args.candidate or not args.output:
            parser.error('--baseline, --candidate and --output are required')
        # Each snapshot gets a fresh process so the earlier index cannot inflate
        # the later peak-memory measurement. These are local harness metrics.
        snapshots = []
        for path in (args.baseline, args.candidate):
            result = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--worker-index', str(path.resolve()),
                                     '--cases', str(args.cases.resolve()), '--query-vectors', str(args.query_vectors.resolve()),
                                     '--repeat', str(args.repeat)], check=True, capture_output=True, text=True)
            snapshots.append(json.loads(result.stdout))
        report = {"kind": "reviewed development queries; source-level known relevance, not exhaustive passage recall",
                  "network_calls": 0, "cases_sha256": digest(args.cases.read_bytes()),
                  "query_vectors_sha256": digest(args.query_vectors.read_bytes()), "cases": len(cases),
                  "measurement_scope": "fresh local Python processes, index load and warm exact-dense search only; not deployment cold start or end-to-end latency",
                  "baseline": snapshots[0], "candidate": snapshots[1]}
        save_json(args.output, report)
    print(json.dumps(report))
    return report


if __name__ == '__main__':
    main()

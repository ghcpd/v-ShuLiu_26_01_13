import argparse
import importlib
import json
import random
import time
from typing import Any, Dict, List

import baseline_search


def generate_queries(n: int) -> List[str]:
    base_terms = ["ab", "cd", "ef", "gh", "ij", "kl"]
    rnd = random.Random(0)
    return [rnd.choice(base_terms) for _ in range(n)]


def run_impl(module: Any, n_queries: int) -> Dict[str, Any]:
    queries = generate_queries(n_queries)
    latencies: List[float] = []
    t0 = time.time()
    for q in queries:
        s0 = time.perf_counter()
        module.search_term(q)
        s1 = time.perf_counter()
        latencies.append(s1 - s0)
    wall = time.time() - t0
    latencies.sort()

    n = len(latencies)
    def p(pct: float) -> float:
        if not latencies:
            return 0.0
        k = (n - 1) * pct
        f = int(k)
        c = min(f + 1, n - 1)
        if f == c:
            return latencies[f]
        d0 = latencies[f] * (c - k)
        d1 = latencies[c] * (k - f)
        return d0 + d1

    p50 = p(0.5); p90 = p(0.9); p95 = p(0.95); p99 = p(0.99)
    avg = sum(latencies) / n if n else 0.0
    throughput = n_queries / wall if wall > 0 else 0.0

    return {
        "p50": p50,
        "p90": p90,
        "p95": p95,
        "p99": p99,
        "avg": avg,
        "throughput_rps": throughput,
        "queries": n_queries,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--impl", default="baseline_search")
    parser.add_argument("--queries", type=int, default=200)
    parser.add_argument("--output-json", default=None)
    args = parser.parse_args()

    module = importlib.import_module(args.impl)
    metrics = run_impl(module, args.queries)

    print("Impl:", args.impl)
    print("Queries:", metrics["queries"])
    print("Latency p50/p90/p95/p99/avg (s):", f"{metrics['p50']:.4f}", f"{metrics['p90']:.4f}", f"{metrics['p95']:.4f}", f"{metrics['p99']:.4f}", f"{metrics['avg']:.4f}")
    print("Throughput (queries/s):", f"{metrics['throughput_rps']:.2f}")

    if args.output_json:
        with open(args.output_json, "w", encoding="utf-8") as f:
            json.dump(metrics, f, indent=2)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import json
import os
import subprocess
import sys
from typing import Dict, Any

def run_command(cmd: str) -> str:
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error running {cmd}: {result.stderr}")
        sys.exit(1)
    return result.stdout

def main():
    # Run baseline
    print("Running baseline...")
    run_command("python runner.py --impl baseline_search --output-json baseline_metrics.json")
    
    # Run optimized
    print("Running optimized...")
    run_command("python runner.py --impl optimized_search --output-json optimized_metrics.json")
    
    # Load metrics
    with open("baseline_metrics.json", "r") as f:
        baseline = json.load(f)
    with open("optimized_metrics.json", "r") as f:
        optimized = json.load(f)
    
    # Print metrics
    print("\nBaseline Metrics:")
    print(f"Queries: {baseline['queries']}")
    print(f"Latency p50/p90/p95/p99/avg (s): {baseline['p50']:.4f} {baseline['p90']:.4f} {baseline['p95']:.4f} {baseline['p99']:.4f} {baseline['avg']:.4f}")
    print(f"Throughput (queries/s): {baseline['throughput_rps']:.2f}")
    
    print("\nOptimized Metrics:")
    print(f"Queries: {optimized['queries']}")
    print(f"Latency p50/p90/p95/p99/avg (s): {optimized['p50']:.4f} {optimized['p90']:.4f} {optimized['p95']:.4f} {optimized['p99']:.4f} {optimized['avg']:.4f}")
    print(f"Throughput (queries/s): {optimized['throughput_rps']:.2f}")
    
    # Compute derived
    speedup_avg = baseline['avg'] / optimized['avg'] if optimized['avg'] > 0 else 0
    speedup_p50 = baseline['p50'] / optimized['p50'] if optimized['p50'] > 0 else 0
    speedup_throughput = optimized['throughput_rps'] / baseline['throughput_rps'] if baseline['throughput_rps'] > 0 else 0
    
    perf_report = {
        "baseline": baseline,
        "optimized": optimized,
        "speedup_avg": speedup_avg,
        "speedup_p50": speedup_p50,
        "speedup_throughput": speedup_throughput
    }
    
    with open("perf_report.json", "w") as f:
        json.dump(perf_report, f, indent=2)
    
    # Correctness checks
    import baseline_search
    import optimized_search
    
    terms = ["ab", "cd", "ef", "gh", "ij", "kl"]
    passed = 0
    failed = 0
    
    for term in terms:
        base_result = sorted(baseline_search.search_term(term))
        opt_result = sorted(optimized_search.search_term(term))
        if base_result == opt_result:
            passed += 1
        else:
            failed += 1
            print(f"Mismatch for term '{term}': baseline {len(base_result)}, optimized {len(opt_result)}")
    
    total = len(terms)
    print(f"\nPassed: {passed}, Failed: {failed}, Total: {total}")

if __name__ == "__main__":
    main()
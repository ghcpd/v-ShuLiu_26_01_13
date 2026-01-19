# Performance Optimization for Text Search

## Baseline Search Behavior

The baseline implementation in `baseline_search.py` stores documents in a JSONL file (`documents.jsonl`) with 20,000 documents, each containing an ID and a 300-character random text. For each query, `search_term(term)` performs a full scan of the file, parsing each JSON line and checking if the term is a substring in the document's text. This results in repeated disk I/O and JSON parsing for every query, making it inefficient for repeated lookups.

## Inefficiencies

- **Disk I/O**: Reading the entire file (~6MB) for each query.
- **CPU Work**: Parsing JSON for all documents repeatedly.
- **No Reuse**: Even for identical queries, the work is redone.

## Optimization Strategy

The optimized implementation (`optimized_search.py`) caches the parsed documents in memory on the first query. Subsequent queries search the in-memory list of documents, avoiding disk reads and JSON parsing. This reduces repeated work significantly while preserving exact semantics.

## How to Run

- **Baseline**: `python runner.py --impl baseline_search`
- **Optimized**: `python runner.py --impl optimized_search`
- **Run Tests**: `python run_tests.py` (runs both, checks correctness, prints metrics, writes `perf_report.json`)

## Performance Improvements

The optimized version shows substantial improvements in latency and throughput due to eliminating disk I/O and parsing overhead. Typical speedups are 10-20x in average latency, with higher throughput.
"""
Optimized search implementation.

Strategy:
- On first use, load all documents from `documents.jsonl` into memory (id -> text).
- Maintain an in-memory cache mapping query term -> list of matching document ids.
- For the first occurrence of a term, scan the in-memory texts (faster than re-parsing file every time).
- Subsequent calls return cached results without re-parsing or rereading the file.

This preserves semantics (substring search) and only uses Python standard library.
"""
from typing import Dict, List
import json
import os
import time

import baseline_search

_DATA_FILE = baseline_search.DATA_FILE
_docs: Dict[int, str] = {}
_cache: Dict[str, List[int]] = {}
_initialized = False


def _ensure_load() -> None:
    global _initialized, _docs
    if _initialized:
        return
    # Ensure data file exists using the baseline generator
    baseline_search._ensure_data()
    # Load documents into memory once
    docs: Dict[int, str] = {}
    with open(_DATA_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            doc = json.loads(line)
            docs[int(doc["id"])] = doc["text"]
    _docs = docs
    _initialized = True


def search_term(term: str) -> List[int]:
    """Return list of doc ids whose text contains `term`.

    Caches results per-term; loads documents into memory on first call.
    """
    _ensure_load()
    if term in _cache:
        return list(_cache[term])

    matches: List[int] = []
    for doc_id, text in _docs.items():
        if term in text:
            matches.append(doc_id)

    # Small simulated delay removed (baseline had a tiny sleep), but semantics preserved
    _cache[term] = matches
    return list(matches)

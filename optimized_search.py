"""Optimized search implementation (caching + 2-gram index).

Behavior:
- Exports search_term(term) with the same semantics as baseline_search.search_term.
- On first call: loads the JSONL dataset once into memory and builds an inverted index
  for 1-grams and 2-grams (overlapping). This avoids repeated disk I/O and JSON parsing.
- For queries:
  - len==1: use unigram posting list (fast).
  - len==2: return 2-gram posting list (fast).
  - len>2: intersect overlapping 2-gram postings to get candidates, then verify
    candidates by checking `term in text` on the in-memory texts.

Design tradeoffs:
- Keeps a full in-memory cache of document texts (loads dataset once). For the
  dataset sizes in this kata this is small and greatly reduces repeated parsing.
- Index is conservative (1- and 2-grams) which is fast for short-term queries and
  keeps memory reasonable.

This module intentionally preserves the small artificial sleep used by the
baseline to make benchmarking comparable.
"""
from __future__ import annotations

import json
import os
import threading
import time
from typing import Dict, List, Set

import baseline_search

_DATA_FILE = baseline_search.DATA_FILE
_lock = threading.Lock()
_initialized = False
_docs: Dict[int, str] = {}
_index_1: Dict[str, List[int]] = {}
_index_2: Dict[str, List[int]] = {}


def _initialize() -> None:
    """Load dataset once and build 1-gram and 2-gram inverted indexes."""
    global _initialized, _docs, _index_1, _index_2
    if _initialized:
        return
    # ensure dataset exists (delegates to baseline's helper)
    baseline_search._ensure_data()

    docs: Dict[int, str] = {}
    idx1: Dict[str, List[int]] = {}
    idx2: Dict[str, List[int]] = {}

    with open(_DATA_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            doc_id = int(obj["id"])  # baseline uses ints
            text = obj["text"]
            docs[doc_id] = text

            # build 1-gram index
            seen1: Set[str] = set()
            for ch in text:
                if ch in seen1:
                    continue
                seen1.add(ch)
                idx1.setdefault(ch, []).append(doc_id)

            # build 2-gram index (overlapping)
            # keep duplicates per doc out by tracking seen bigrams per doc
            seen2: Set[str] = set()
            for i in range(len(text) - 1):
                g = text[i : i + 2]
                if g in seen2:
                    continue
                seen2.add(g)
                idx2.setdefault(g, []).append(doc_id)

    # assign into module-level caches
    _docs = docs
    _index_1 = idx1
    _index_2 = idx2
    _initialized = True


def _posting_intersection(postings: List[List[int]]) -> List[int]:
    """Intersect multiple posting lists (lists of ints). Return sorted list."""
    if not postings:
        return []
    # start from smallest posting to reduce work
    postings.sort(key=len)
    res: Set[int] = set(postings[0])
    for p in postings[1:]:
        res &= set(p)
        if not res:
            return []
    return sorted(res)


def search_term(term: str) -> List[int]:
    """Return list of document ids whose `text` contains `term`.

    Semantics match baseline_search.search_term exactly (substring match).
    """
    if not term:
        return []

    # lazy, thread-safe init
    if not _initialized:
        with _lock:
            if not _initialized:
                _initialize()

    # fast-paths using the index
    if len(term) == 1:
        res = _index_1.get(term, [])
        time.sleep(0.001)
        return list(res)

    if len(term) == 2:
        res = _index_2.get(term, [])
        time.sleep(0.001)
        return list(res)

    # len(term) > 2: intersect overlapping 2-gram postings to get candidates
    grams: List[str] = [term[i : i + 2] for i in range(len(term) - 1)]
    postings: List[List[int]] = []
    for g in grams:
        p = _index_2.get(g)
        if p is None:
            # if any gram is unseen, there are no matches
            time.sleep(0.001)
            return []
        postings.append(p)

    candidates = _posting_intersection(postings)
    # verify candidates against the in-memory texts
    out: List[int] = [doc_id for doc_id in candidates if term in _docs[doc_id]]
    time.sleep(0.001)
    return out

import json
import os
import time
from typing import Dict, List, Set

DATA_FILE = "documents.jsonl"

# Module-level caches built on first use
_docs: Dict[int, str] = {}
_char_index: Dict[str, Set[int]] = {}
_bigram_index: Dict[str, Set[int]] = {}
_built = False
_result_cache: Dict[str, List[int]] = {}


def _ensure_data(num_docs: int = 20000) -> None:
    # Reuse the same data file as the baseline implementation
    if os.path.exists(DATA_FILE):
        return
    # If the dataset is missing, delegate creation to the baseline code path
    # to keep dataset generation consistent.
    import baseline_search as _bs

    _bs._ensure_data(num_docs)


def _build_indexes() -> None:
    global _built
    if _built:
        return
    _ensure_data()

    # Load all documents into memory (one-time cost). This avoids repeated
    # file I/O and JSON parsing that the baseline does on every query.
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            doc = json.loads(line)
            doc_id = doc["id"]
            text = doc["text"]
            _docs[doc_id] = text

            # Build a simple inverted index for single characters and
            # 2-character bigrams. These indexes provide a fast candidate
            # set for many short-term queries while keeping the index small
            # and cheap to build.
            seen_chars = set()
            for ch in text:
                if ch not in seen_chars:
                    _char_index.setdefault(ch, set()).add(doc_id)
                    seen_chars.add(ch)

            # bigrams (overlapping)
            for i in range(len(text) - 1):
                bg = text[i : i + 2]
                _bigram_index.setdefault(bg, set()).add(doc_id)

    _built = True


def search_term(term: str) -> List[int]:
    """
    Find document IDs whose `text` contains `term`.

    Optimization strategy (keeps semantics):
    - On first call load all documents into memory to avoid repeated disk reads
      and JSON parsing.
    - Build small inverted indexes for single characters and 2-character
      bigrams. For short terms these indexes give a tight candidate set which
      we then verify with `term in text` to preserve exact substring semantics.
    - Memoize results for repeated queries.
    """
    # Mirror the small sleep the baseline performs so timings remain comparable.
    _build_indexes()

    if not term:
        time.sleep(0.001)
        return []

    if term in _result_cache:
        # Return a copy to avoid accidental external mutation
        time.sleep(0.001)
        return list(_result_cache[term])

    candidates: Set[int]
    if len(term) == 1:
        candidates = set(_char_index.get(term, set()))
    elif len(term) == 2:
        candidates = set(_bigram_index.get(term, set()))
    else:
        # For longer terms: intersect bigram candidate sets for each sliding
        # bigram in the query. If any bigram is not present, no documents
        # can match.
        parts = [term[i : i + 2] for i in range(len(term) - 1)]
        sets = []
        for p in parts:
            s = _bigram_index.get(p)
            if s is None:
                candidates = set()
                break
            sets.append(s)
        else:
            # intersect starting from the smallest set for efficiency
            sets.sort(key=len)
            candidates = set(sets[0])
            for s in sets[1:]:
                candidates.intersection_update(s)

    # Verify exact containment (keeps semantics identical to baseline)
    matches = [doc_id for doc_id in sorted(candidates) if term in _docs[doc_id]]

    # Cache the result for repeated queries
    _result_cache[term] = list(matches)

    time.sleep(0.001)
    return list(matches)

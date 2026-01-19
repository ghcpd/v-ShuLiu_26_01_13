import json
import os
from typing import Dict, List, Any

DATA_FILE = "documents.jsonl"
_cached_docs: List[Dict[str, Any]] = []

def _load_docs() -> None:
    global _cached_docs
    if _cached_docs:
        return
    if not os.path.exists(DATA_FILE):
        # Should not happen, but to match baseline
        import baseline_search
        baseline_search._ensure_data()
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            doc = json.loads(line)
            _cached_docs.append(doc)

def search_term(term: str) -> List[int]:
    _load_docs()
    matches: List[int] = []
    for doc in _cached_docs:
        if term in doc["text"]:
            matches.append(doc["id"])
    return matches
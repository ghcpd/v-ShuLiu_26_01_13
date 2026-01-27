import json
import os
from typing import Dict, List

DATA_FILE = "documents.jsonl"

# Global cache: document ID -> text content
_doc_cache: Dict[int, str] = {}
_cache_built = False


def _ensure_data(num_docs: int = 20000) -> None:
    """Ensure data file exists (delegate to baseline behavior)."""
    if os.path.exists(DATA_FILE):
        return
    import random
    import string
    rnd = random.Random(0)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        for i in range(num_docs):
            text = "".join(rnd.choice(string.ascii_lowercase + " ") for _ in range(300))
            json.dump({"id": i, "text": text}, f, separators=(",", ":"))
            f.write("\n")


def _build_cache() -> None:
    """Load all documents into memory once for fast repeated searches."""
    global _doc_cache, _cache_built
    if _cache_built:
        return
    
    _ensure_data()
    _doc_cache.clear()
    
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            doc = json.loads(line)
            _doc_cache[doc["id"]] = doc["text"]
    
    _cache_built = True


def search_term(term: str) -> List[int]:
    """
    Search for documents containing the term using cached documents.
    Returns sorted list of document IDs (preserves baseline semantics).
    """
    _build_cache()
    
    # Search through cached documents for substring match
    matches: List[int] = []
    for doc_id in sorted(_doc_cache.keys()):
        if term in _doc_cache[doc_id]:
            matches.append(doc_id)
    
    return matches

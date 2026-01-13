import json
import os
import random
import string
import time
from typing import Dict, List

DATA_FILE = "documents.jsonl"


def _ensure_data(num_docs: int = 20000) -> None:
    if os.path.exists(DATA_FILE):
        return
    rnd = random.Random(0)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        for i in range(num_docs):
            text = "".join(rnd.choice(string.ascii_lowercase + " ") for _ in range(300))
            json.dump({"id": i, "text": text}, f, separators=(",", ":"))
            f.write("\n")


def search_term(term: str) -> List[int]:
    # Baseline: full file scan for every query, parsing JSON line by line.
    _ensure_data()
    matches: List[int] = []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            doc = json.loads(line)
            if term in doc["text"]:
                matches.append(doc["id"])
    time.sleep(0.001)
    return matches

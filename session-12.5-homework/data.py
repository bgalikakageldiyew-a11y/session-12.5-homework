from __future__ import annotations

import json
from pathlib import Path
from typing import List, Dict, Any


def load_books(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []

    try:
        raw = path.read_text(encoding="utf-8")
        if not raw.strip():
            return []
        data = json.loads(raw)
        if isinstance(data, list):
            return data
    except (OSError, json.JSONDecodeError):
        # If file is corrupted, start from an empty list instead of crashing.
        return []

    return []


def save_books(path: Path, books: List[Dict[str, Any]]) -> None:
    path.write_text(json.dumps(books, indent=2, ensure_ascii=False), encoding="utf-8")


def get_next_id(books: List[Dict[str, Any]]) -> int:
    if not books:
        return 1
    return max(book.get("id", 0) for book in books) + 1


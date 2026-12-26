"""Rebuild SQLite FTS5 (title + keywords + abstract). Chroma embeddings unchanged."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import get_settings
from src.ingest.store import MetadataStore


def main() -> None:
    settings = get_settings()
    print(f"SQLite: {settings.sqlite_path}")
    print("Buduję FTS (może potrwać kilka–kilkanaście minut przy ~600k rekordów)...")
    store = MetadataStore(settings.sqlite_path)
    store.rebuild_lexical_index()
    store.close()
    print("Gotowe. fts_ready_v2=1 (wyszukiwanie słowne obejmuje abstrakty).")


if __name__ == "__main__":
    main()
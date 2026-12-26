#!/usr/bin/env python
"""Import merged Basal POL-on labels into SQLite publication_fields."""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import get_settings


def main() -> None:
    parser = argparse.ArgumentParser(description="Import basal POL-on assignments to SQLite")
    parser.add_argument(
        "--assignments",
        type=Path,
        required=True,
        help="JSONL: object_id, domain_code, domain_key, discipline_code, discipline_key, confidence",
    )
    parser.add_argument("--replace-fields", action="store_true", help="Overwrite publication_fields")
    args = parser.parse_args()

    settings = get_settings()
    conn = sqlite3.connect(str(settings.sqlite_path))
    if args.replace_fields:
        conn.execute("DELETE FROM publication_fields")

    pending: list[tuple[str, str]] = []
    count = 0
    for line in args.assignments.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        object_id = str(row.get("object_id") or row.get("id") or "")
        discipline_key = (row.get("discipline_key") or row.get("discipline_code") or "").strip()
        domain_key = (row.get("domain_key") or row.get("domain_code") or "").strip()
        label = discipline_key or domain_key
        if not object_id or not label:
            continue
        confidence = float(row.get("confidence") or 0.0)
        if confidence and confidence < float(row.get("min_confidence", 0.0) or 0.0):
            continue
        pending.append((object_id, label))
        if len(pending) >= 10000:
            conn.executemany(
                "INSERT OR REPLACE INTO publication_fields(object_id, field) VALUES (?, ?)",
                pending,
            )
            count += len(pending)
            pending.clear()
    if pending:
        conn.executemany(
            "INSERT OR REPLACE INTO publication_fields(object_id, field) VALUES (?, ?)",
            pending,
        )
        count += len(pending)
    conn.commit()
    conn.close()
    print(f"imported {count} rows into {settings.sqlite_path}", flush=True)


if __name__ == "__main__":
    main()
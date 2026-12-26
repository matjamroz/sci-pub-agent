#!/usr/bin/env python
"""Build per-publication states and Basal batch lines from publications.jsonl."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.fetch_polon_taxonomy import DEFAULT_OUT as TAXONOMY_PATH
from src.ingest.load_jsonl import parse_raw_record


def publication_state(raw: dict, abstract_chars: int = 2400) -> tuple[str, str]:
    pub = parse_raw_record(raw)
    parts = [
        f"object_id: {pub.object_id}",
        f"title: {pub.title}",
        f"year: {pub.year or ''}",
    ]
    keywords = pub.keyword_list()[:60]
    if keywords:
        parts.append("keywords: " + "; ".join(keywords[:60]))
    abstract = pub.primary_abstract() or ""
    if len(abstract) > abstract_chars:
        abstract = abstract[: abstract_chars - 1].rsplit(" ", 1)[0] + "…"
    if abstract:
        parts.append("abstract: " + abstract)
    return pub.object_id, "\n".join(parts)


def basal_item(state: str, question: dict) -> dict:
    qid = question["question_id"]
    return {
        "state": state,
        "questions": {
            qid: {
                "type": "choice",
                "instructions": question["instructions"],
                "criteria": question["criteria"],
            }
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare Basal JSONL for POL-on domain step")
    parser.add_argument(
        "--jsonl",
        type=Path,
        default=Path.home() / "Downloads" / "publications.jsonl",
    )
    parser.add_argument("--taxonomy", type=Path, default=TAXONOMY_PATH)
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "data" / "processed" / "basal" / "items_domain.jsonl",
    )
    parser.add_argument("--limit", type=int, default=0, help="0 = all lines")
    parser.add_argument("--abstract-chars", type=int, default=2400)
    parser.add_argument("--resume-from", type=Path, default=None, help="Skip object_ids already in this jsonl")
    args = parser.parse_args()

    taxonomy = json.loads(args.taxonomy.read_text(encoding="utf-8"))
    domain_q = taxonomy["domain_question"]
    done: set[str] = set()
    if args.resume_from and args.resume_from.exists():
        for line in args.resume_from.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("id"):
                done.add(str(row["id"]))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    skipped = 0
    with args.jsonl.open(encoding="utf-8") as src, args.out.open("w", encoding="utf-8") as dst:
        for line_no, line in enumerate(src, start=1):
            if args.limit and written >= args.limit:
                break
            line = line.strip()
            if not line:
                continue
            raw = json.loads(line)
            object_id, state = publication_state(raw, abstract_chars=args.abstract_chars)
            if object_id in done:
                skipped += 1
                continue
            item = basal_item(state, domain_q)
            item["id"] = object_id
            dst.write(json.dumps(item, ensure_ascii=False) + "\n")
            written += 1
            if written % 50000 == 0:
                print(f"  prepared {written} (line {line_no})", flush=True)
    print(f"wrote {written} items to {args.out} (skipped resume {skipped})", flush=True)


if __name__ == "__main__":
    main()
"""MRR@10 before and after the reranker, on the saved retrieval sample."""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import get_settings
from src.retrieve.search import rerank_hits

SRC = ROOT / "eval" / "rerun_retrieval_check.json"
OUT = ROOT / "eval" / "rerank_mrr_check.json"


def mrr(ranked: list[str], gold: str) -> float:
    top = ranked[:10]
    if gold not in top:
        return 0.0
    return 1.0 / (top.index(gold) + 1)


def main() -> None:
    payload = json.loads(SRC.read_text(encoding="utf-8"))
    questions = payload["questions"]
    conn = sqlite3.connect(str(get_settings().sqlite_path))
    before: list[float] = []
    after: list[float] = []
    recall_changed = 0
    for i, question in enumerate(questions, start=1):
        ids = list(question["rrf_ids"][:10])
        gold = question["object_id"]
        before.append(mrr(ids, gold))
        hits = []
        for oid in ids:
            row = conn.execute(
                "SELECT title, abstract FROM publications WHERE object_id = ?",
                (oid,),
            ).fetchone()
            title = (row[0] or "") if row else ""
            abstract = (row[1] or "") if row else ""
            hits.append(
                {
                    "id": oid,
                    "text": "\n\n".join(part for part in (title, abstract) if part),
                    "metadata": {"object_id": oid, "title": title},
                }
            )
        ranked = [hit["metadata"]["object_id"] for hit in rerank_hits(question["query"], hits)]
        after.append(mrr(ranked, gold))
        if (gold in ids[:10]) != (gold in ranked[:10]):
            recall_changed += 1
        if i % 50 == 0 or i == len(questions):
            print(f"rerank {i}/{len(questions)}", flush=True)
    summary = {
        "n": len(questions),
        "mrr_rrf": round(sum(before) / len(before), 3),
        "mrr_rerank": round(sum(after) / len(after), 3),
        "recall_changed": recall_changed,
    }
    print(json.dumps(summary, ensure_ascii=False), flush=True)
    OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    conn.close()


if __name__ == "__main__":
    main()

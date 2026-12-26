"""One-off check: current retrieval vs the seminar slide protocol.

The original 200 papers were not saved. This rebuilds the same question
types on a new random sample and scores BM25, vectors, and RRF.
"""

from __future__ import annotations

import json
import random
import re
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import get_settings
from src.ingest.store import MetadataStore
from src.retrieve.lexical import fts_match
from src.retrieve.search import fuse_ranks
from src.translate import text_language

SEED = 20261221
N_PAPERS = 200
N_POLISH = 99
OUT = ROOT / "eval" / "rerun_retrieval_check.json"

_WORD = re.compile(r"[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]{4,}")
_SKIP = {
    "physical",
    "astronomy",
    "classification",
    "scheme",
    "study",
    "analysis",
    "based",
    "using",
    "with",
    "from",
    "that",
    "this",
    "poland",
    "polish",
}


def object_id_of(hit: dict) -> str:
    meta = hit.get("metadata") or {}
    oid = str(meta.get("object_id") or "")
    if oid:
        return oid
    raw = str(hit.get("id") or "")
    return raw.split("::", 1)[0]


def keyword_tokens(keywords: str, title: str) -> list[str]:
    text = re.sub(r"\[[^\]]*\]", " ", keywords or "")
    words: list[str] = []
    seen: set[str] = set()
    for source in (text, title or ""):
        for word in _WORD.findall(source):
            key = word.lower()
            if key in seen or key in _SKIP:
                continue
            seen.add(key)
            words.append(word)
        if len(words) >= 3 and source is text:
            break
    return words


def abstract_sentence(abstract: str, title: str) -> str | None:
    parts = re.split(r"(?<=[.!?])\s+", (abstract or "").strip())
    usable = []
    title_l = (title or "").strip().lower()
    for part in parts:
        words = part.split()
        if 8 <= len(words) <= 40 and part.strip().lower() != title_l:
            usable.append(part.strip())
    if not usable:
        return None
    return usable[1] if len(usable) > 1 else usable[0]


def recall_mrr(ranked: list[str], gold: str) -> tuple[float, float]:
    top = ranked[:10]
    if gold in top:
        return 1.0, 1.0 / (top.index(gold) + 1)
    return 0.0, 0.0


def mean(values: list[float]) -> float:
    return round(sum(values) / len(values), 3) if values else 0.0


def build_old_fts(src: sqlite3.Connection, path: Path) -> sqlite3.Connection:
    if path.exists():
        path.unlink()
    old = sqlite3.connect(str(path))
    old.execute(
        """
        CREATE VIRTUAL TABLE publications_fts USING fts5(
            object_id UNINDEXED,
            title,
            keywords,
            tokenize = 'unicode61 remove_diacritics 2'
        )
        """
    )
    cursor = src.execute("SELECT object_id, title, keywords FROM publications")
    pending: list[tuple[str, str, str]] = []
    inserted = 0
    while True:
        rows = cursor.fetchmany(4000)
        if not rows:
            break
        pending.extend((row[0], row[1] or "", row[2] or "") for row in rows)
        if len(pending) >= 8000:
            old.executemany(
                "INSERT INTO publications_fts(object_id, title, keywords) VALUES (?, ?, ?)",
                pending,
            )
            inserted += len(pending)
            pending.clear()
            print(f"  old fts {inserted}", flush=True)
    if pending:
        old.executemany(
            "INSERT INTO publications_fts(object_id, title, keywords) VALUES (?, ?, ?)",
            pending,
        )
        inserted += len(pending)
    old.commit()
    print(f"  old fts done {inserted}", flush=True)
    return old


def search_old(old: sqlite3.Connection, match: str, limit: int) -> list[dict]:
    rows = old.execute(
        """
        SELECT object_id, bm25(publications_fts) AS score
        FROM publications_fts
        WHERE publications_fts MATCH ?
        ORDER BY score
        LIMIT ?
        """,
        (match, limit),
    ).fetchall()
    return [
        {"id": f"{row[0]}::0", "metadata": {"object_id": row[0]}, "text": ""}
        for row in rows
    ]


def sample_questions(conn: sqlite3.Connection) -> list[dict]:
    rng = random.Random(SEED)
    rows = conn.execute(
        """
        SELECT object_id, title, keywords, abstract
        FROM publications
        WHERE title IS NOT NULL AND trim(title) != ''
          AND abstract IS NOT NULL AND length(trim(abstract)) >= 80
        """
    ).fetchall()
    eligible = []
    for object_id, title, keywords, abstract in rows:
        tokens = keyword_tokens(keywords or "", title or "")
        sentence = abstract_sentence(abstract or "", title or "")
        if len(tokens) < 3 or not sentence:
            continue
        eligible.append(
            {
                "object_id": object_id,
                "title": title or "",
                "keywords": keywords or "",
                "abstract": abstract or "",
                "tokens": tokens,
                "sentence": sentence,
            }
        )
    picked = rng.sample(eligible, N_PAPERS)
    english = [row for row in picked if text_language(row["title"]) == "en"]
    polish_ids = {row["object_id"] for row in rng.sample(english, min(N_POLISH, len(english)))}

    questions: list[dict] = []
    for row in picked:
        questions.append(
            {
                "kind": "keywords",
                "object_id": row["object_id"],
                "query": " ".join(row["tokens"][:3]),
                "title": row["title"],
            }
        )
        questions.append(
            {
                "kind": "abstract",
                "object_id": row["object_id"],
                "query": row["sentence"],
                "title": row["title"],
            }
        )
        if row["object_id"] in polish_ids:
            questions.append(
                {
                    "kind": "polish_title",
                    "object_id": row["object_id"],
                    "query": row["title"],
                    "title": row["title"],
                    "needs_translation": True,
                }
            )
    return questions


def translate_titles(questions: list[dict]) -> None:
    from src.translate import _translate

    pending = [q for q in questions if q.get("needs_translation")]
    print(f"translating {len(pending)} English titles to Polish", flush=True)
    for i, question in enumerate(pending, start=1):
        question["query"] = _translate(question["title"], "en", "pl")
        question["needs_translation"] = False
        if i % 20 == 0 or i == len(pending):
            print(f"  translated {i}/{len(pending)}", flush=True)


def score_lexical(questions: list[dict], store: MetadataStore, old: sqlite3.Connection) -> None:
    for i, question in enumerate(questions, start=1):
        match = fts_match(question["query"])
        current = store.search_lexical(match, limit=24) if match else []
        previous = search_old(old, match, 24) if match else []
        question["bm25_ids"] = [object_id_of(hit) for hit in current]
        question["bm25_old_ids"] = [object_id_of(hit) for hit in previous]
        question["sparse_hits"] = current
        if i % 50 == 0 or i == len(questions):
            print(f"  bm25 {i}/{len(questions)}", flush=True)


def score_vectors(questions: list[dict]) -> None:
    from src.embeddings import embed_texts
    from src.retrieve.index import VectorIndex

    print("loading vectors", flush=True)
    index = VectorIndex()
    queries = [q["query"] for q in questions]
    started = time.time()
    vectors = embed_texts(queries)
    print(f"embedded {len(queries)} in {time.time() - started:.1f}s", flush=True)
    for i, question in enumerate(questions):
        hits = index.query_embedding(vectors[i], top_k=24)
        question["dense_hits"] = hits
        question["vector_ids"] = [object_id_of(hit) for hit in hits]
        fused = fuse_ranks([hits, question.get("sparse_hits") or []])
        question["rrf_ids"] = [object_id_of(hit) for hit in fused]
        if (i + 1) % 50 == 0 or i + 1 == len(questions):
            print(f"  vectors {i + 1}/{len(questions)}", flush=True)


def summarize(questions: list[dict]) -> dict:
    kinds = ["keywords", "abstract", "polish_title"]
    methods = {
        "bm25_old": "bm25_old_ids",
        "bm25": "bm25_ids",
        "vectors": "vector_ids",
        "rrf": "rrf_ids",
    }
    summary: dict = {"n": len(questions), "seed": SEED, "by_kind": {}, "overall": {}}
    for method, key in methods.items():
        recalls = []
        mrrs = []
        for question in questions:
            if key not in question:
                continue
            rec, rr = recall_mrr(question[key], question["object_id"])
            recalls.append(rec)
            mrrs.append(rr)
        if recalls:
            summary["overall"][method] = {
                "recall@10": mean(recalls),
                "mrr@10": mean(mrrs),
                "n": len(recalls),
            }
    for kind in kinds:
        block = {"n": sum(1 for q in questions if q["kind"] == kind)}
        for method, key in methods.items():
            recalls = []
            mrrs = []
            for question in questions:
                if question["kind"] != kind or key not in question:
                    continue
                rec, rr = recall_mrr(question[key], question["object_id"])
                recalls.append(rec)
                mrrs.append(rr)
            if recalls:
                block[method] = {"recall@10": mean(recalls), "mrr@10": mean(mrrs)}
        summary["by_kind"][kind] = block
    return summary


def resume_vectors() -> None:
    settings = get_settings()
    payload = json.loads(OUT.read_text(encoding="utf-8"))
    questions = payload["questions"]
    store = MetadataStore(settings.sqlite_path)
    print(f"rescoring BM25 for {len(questions)} saved questions", flush=True)
    for i, question in enumerate(questions, start=1):
        match = fts_match(question["query"])
        question["sparse_hits"] = store.search_lexical(match, limit=24) if match else []
        question["bm25_ids"] = [object_id_of(hit) for hit in question["sparse_hits"]]
        if i % 100 == 0 or i == len(questions):
            print(f"  bm25 {i}/{len(questions)}", flush=True)
    score_vectors(questions)
    summary = summarize(questions)
    # Keep the old-BM25 breakdown from the first pass.
    previous = payload.get("summary") or {}
    if "bm25_old" in (previous.get("overall") or {}):
        summary["overall"]["bm25_old"] = previous["overall"]["bm25_old"]
        for kind, block in (previous.get("by_kind") or {}).items():
            if kind in summary["by_kind"] and "bm25_old" in block:
                summary["by_kind"][kind]["bm25_old"] = block["bm25_old"]
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)
    OUT.write_text(
        json.dumps(
            {
                "summary": summary,
                "questions": [
                    {k: v for k, v in q.items() if k not in {"sparse_hits", "dense_hits"}}
                    for q in questions
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    store.close()


def main() -> None:
    if "--vectors-from-saved" in sys.argv:
        resume_vectors()
        return
    settings = get_settings()
    conn = sqlite3.connect(str(settings.sqlite_path))
    print("sampling questions", flush=True)
    questions = sample_questions(conn)
    print(
        "questions",
        len(questions),
        {kind: sum(1 for q in questions if q["kind"] == kind) for kind in ("keywords", "abstract", "polish_title")},
        flush=True,
    )
    translate_titles(questions)
    print("building title+keywords index for the old BM25", flush=True)
    old = build_old_fts(conn, settings.data_dir / "processed" / "_eval_fts_title_kw.db")
    store = MetadataStore(settings.sqlite_path)
    print("scoring BM25", flush=True)
    score_lexical(questions, store, old)
    partial = summarize(questions)
    print(json.dumps(partial, ensure_ascii=False, indent=2), flush=True)
    OUT.write_text(json.dumps({"summary": partial, "questions": [
        {k: v for k, v in q.items() if k not in {"sparse_hits", "dense_hits"}}
        for q in questions
    ]}, ensure_ascii=False), encoding="utf-8")

    if "--bm25-only" in sys.argv:
        store.close()
        old.close()
        conn.close()
        return

    score_vectors(questions)
    summary = summarize(questions)
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)
    OUT.write_text(
        json.dumps(
            {
                "summary": summary,
                "questions": [
                    {k: v for k, v in q.items() if k not in {"sparse_hits", "dense_hits"}}
                    for q in questions
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    store.close()
    old.close()
    conn.close()


if __name__ == "__main__":
    main()

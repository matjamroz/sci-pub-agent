#!/usr/bin/env python
"""Step 2: Basal items for POL-on discipline choice within each assigned domain."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.basal_polon_prepare import basal_item, publication_state
from scripts.fetch_polon_taxonomy import DEFAULT_OUT as TAXONOMY_PATH


def load_domain_answers(path: Path) -> dict[str, str]:
    """Map object_id -> domain key from basal-run domain output."""
    found: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        object_id = str(row.get("id") or row.get("object_id") or "")
        answers = row.get("answers") or {}
        domain = answers.get("domain") or answers.get("domain_question")
        if isinstance(domain, dict):
            choice = domain.get("choice")
        else:
            choice = None
        if object_id and choice:
            found[object_id] = str(choice)
    return found


def domain_by_key(taxonomy: dict) -> dict[str, dict]:
    return {d["key"]: d for d in taxonomy["domains"]}


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare discipline-step Basal JSONL")
    parser.add_argument(
        "--jsonl",
        type=Path,
        default=Path.home() / "Downloads" / "publications.jsonl",
    )
    parser.add_argument("--taxonomy", type=Path, default=TAXONOMY_PATH)
    parser.add_argument(
        "--domain-answers",
        type=Path,
        required=True,
        help="basal-run output from items_domain.jsonl",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "data" / "processed" / "basal" / "items_discipline.jsonl",
    )
    parser.add_argument("--abstract-chars", type=int, default=2400)
    parser.add_argument("--min-confidence", type=float, default=0.0)
    args = parser.parse_args()

    taxonomy = json.loads(args.taxonomy.read_text(encoding="utf-8"))
    by_key = domain_by_key(taxonomy)
    domain_answers = load_domain_answers(args.domain_answers)

    pub_index: dict[str, dict] = {}
    with args.jsonl.open(encoding="utf-8") as handle:
        for line in handle:
            raw = json.loads(line)
            pub_index[str(raw["objectId"])] = raw

    args.out.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    missing = 0
    with args.out.open("w", encoding="utf-8") as dst:
        for object_id, domain_key in domain_answers.items():
            domain = by_key.get(domain_key)
            raw = pub_index.get(object_id)
            if domain is None or raw is None:
                missing += 1
                continue
            steps = domain.get("discipline_steps") or []
            if not steps:
                continue
            _, state = publication_state(raw, abstract_chars=args.abstract_chars)
            state = state + f"\nassigned_domain: {domain.get('name_pl', domain_key)}"
            # For now emit first discipline step; oversized domains need a small resolver script later.
            step = steps[0]
            item = basal_item(state, step)
            item["id"] = object_id
            item["domain_key"] = domain_key
            if len(steps) > 1:
                item["note"] = "domain has >10 disciplines; run remaining discipline_parts after this pass"
            dst.write(json.dumps(item, ensure_ascii=False) + "\n")
            written += 1
    print(f"wrote {written} discipline items to {args.out} (missing {missing})", flush=True)


if __name__ == "__main__":
    main()
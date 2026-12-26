#!/usr/bin/env python
"""Download POL-on domains/disciplines from RAD-on and write basal-ready taxonomy JSON."""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "data" / "processed" / "polon_taxonomy.json"

DOMAINS_URL = "https://radon.nauka.gov.pl/opendata/polon/dictionaries/shared/domains"
DISCIPLINES_URL = "https://radon.nauka.gov.pl/opendata/polon/dictionaries/shared/disciplines"


def _get(url: str) -> list[dict]:
    with urllib.request.urlopen(url, timeout=120) as resp:
        data = json.loads(resp.read().decode())
    if not isinstance(data, list):
        raise TypeError(f"Expected list from {url}, got {type(data)}")
    return data


def _domain_bucket(code: str) -> str:
    match = re.match(r"DZ(\d{4})", code or "")
    return match.group(1) if match else ""


def _discipline_bucket(code: str) -> str:
    match = re.match(r"DS(\d{4})", code or "")
    return match.group(1) if match else ""


def _slug(code: str) -> str:
    return (code or "").replace(" ", "_")


def _chunk(items: list[dict], size: int = 10) -> list[list[dict]]:
    return [items[i : i + size] for i in range(0, len(items), size)]


def build_taxonomy() -> dict:
    domains = sorted(_get(DOMAINS_URL), key=lambda row: row.get("code", ""))
    disciplines = _get(DISCIPLINES_URL)
    by_bucket: dict[str, list[dict]] = defaultdict(list)
    for row in disciplines:
        bucket = _discipline_bucket(str(row.get("code", "")))
        if bucket:
            by_bucket[bucket].append(row)

    out_domains: list[dict] = []
    for dom in domains:
        code = str(dom.get("code", ""))
        bucket = _domain_bucket(code)
        kids = sorted(by_bucket.get(bucket, []), key=lambda row: row.get("namePl", ""))
        discipline_rows = [
            {
                "code": k["code"],
                "name_pl": k.get("namePl", ""),
                "name_en": k.get("nameEn", ""),
                "key": _slug(str(k["code"])),
            }
            for k in kids
        ]
        # Basal allows up to 10 options per choice; split if needed.
        steps: list[dict] = []
        if len(discipline_rows) <= 10:
            steps.append(
                {
                    "question_id": "discipline",
                    "instructions": "Która dyscyplina naukowa najlepiej opisuje tę publikację?",
                    "criteria": {
                        row["key"]: f"{row['name_pl']} (dyscyplina POL-on / POL-on discipline)"
                        for row in discipline_rows
                    },
                }
            )
        else:
            for index, chunk in enumerate(_chunk(discipline_rows, 10), start=1):
                steps.append(
                    {
                        "question_id": f"discipline_part_{index}",
                        "instructions": (
                            f"Która dyscyplina (część {index}/{len(_chunk(discipline_rows, 10))}) "
                            "najlepiej opisuje tę publikację? Wybierz jedną lub "
                            f"part_{index}_none jeśli żadna z tej listy."
                        ),
                        "criteria": {
                            **{
                                row["key"]: f"{row['name_pl']} (dyscyplina POL-on)"
                                for row in chunk
                            },
                            f"part_{index}_none": "Żadna z powyższych — przejdę do kolejnej listy",
                        },
                    }
                )
        out_domains.append(
            {
                "code": code,
                "key": _slug(code),
                "name_pl": dom.get("namePl", ""),
                "name_en": dom.get("nameEn", ""),
                "disciplines": discipline_rows,
                "discipline_steps": steps,
            }
        )

    domain_criteria = {
        row["key"]: f"{row['name_pl']} — dziedzina nauki w klasyfikacji POL-on"
        for row in out_domains
    }
    return {
        "source": "RAD-on POL-on dictionaries",
        "urls": {"domains": DOMAINS_URL, "disciplines": DISCIPLINES_URL},
        "domain_question": {
            "question_id": "domain",
            "instructions": (
                "Do której dziedziny naukowej (POL-on) należy ta publikacja? "
                "Opieraj się na tytule, słowach kluczowych i abstrakcie."
            ),
            "criteria": domain_criteria,
        },
        "domains": out_domains,
        "basal_max_options": 10,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch POL-on taxonomy for Basal grouping")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    payload = build_taxonomy()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    counts = {d["name_pl"]: len(d["disciplines"]) for d in payload["domains"]}
    print(f"wrote {args.out}", flush=True)
    print("dyscypliny na dziedzinę:", counts, flush=True)
    over = [name for name, n in counts.items() if n > 10]
    if over:
        print("dziedziny z >10 dyscyplinami (wieloetapowy wybór):", over, flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(1) from exc
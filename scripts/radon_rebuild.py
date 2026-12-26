#!/usr/bin/env python
"""Rebuild the publications JSONL from the public RAD-on (PBN) API.

    python scripts/radon_rebuild.py download
    python scripts/radon_rebuild.py build
    python scripts/radon_rebuild.py compare --reference path/to/publications.jsonl

The API pages by `lastRefresh`: the token is base64 of the last record's
timestamp and the next page starts strictly after it, so records sharing that
millisecond are skipped. Each page here restarts one millisecond earlier and
duplicates are dropped by `objectId`.
"""
from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import http.client
import json
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "radon"
RAW = DATA / "raw"
STATE = DATA / "download_state.json"
REBUILT = DATA / "publications_rebuilt.jsonl"
COMPARE = DATA / "compare"

API = "https://radon.nauka.gov.pl/opendata/polon/publications"
PAGE = 100
TOP_KEYS = ("objectId", "title", "year", "doi", "abstracts", "keywords", "authors", "openAccess")
AUTHOR_KEYS = ("objectId", "name", "lastName", "uuid", "orcidId", "documentHash")


def keep(rec: dict) -> bool:
    return (
        rec.get("year") is not None
        and bool(rec.get("abstracts"))
        and bool(rec.get("keywords"))
        and bool(rec.get("authors"))
    )


def to_line(rec: dict) -> str:
    out = {key: rec.get(key) for key in TOP_KEYS}
    out["authors"] = [{key: a.get(key) for key in AUTHOR_KEYS} for a in rec.get("authors") or []]
    return json.dumps(out, ensure_ascii=False)


def fetch(after_ms: int | None) -> dict:
    params = {"resultNumbers": str(PAGE)}
    if after_ms is not None:
        params["token"] = base64.b64encode(str(after_ms).encode()).decode()
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "sci-pub-agent/rebuild"})
    delay = 2.0
    for attempt in range(10):
        try:
            with urllib.request.urlopen(req, timeout=180) as response:
                return json.loads(response.read().decode("utf-8"))
        except (OSError, http.client.HTTPException, json.JSONDecodeError) as exc:
            if isinstance(exc, urllib.error.HTTPError) and exc.code == 400:
                raise
            if attempt == 9:
                raise
            print(f"retry {attempt + 1} after {type(exc).__name__}: {exc}", flush=True)
            time.sleep(delay)
            delay = min(delay * 2, 120)
    raise RuntimeError("unreachable")


class Planner:
    """Time ranges [start, end) still to fetch; busy ranges are split for idle workers."""

    def __init__(self, ranges: list[list[int]], workers: int):
        self.lock = threading.Lock()
        self.pending = [list(r) for r in ranges]
        self.active: dict[int, list[int]] = {}
        self.workers = workers
        self.records = 0
        self.pages = 0
        self.tie_pages = 0
        self.failed: list[list[int]] = []

    def take(self, worker: int) -> list[int] | None:
        while True:
            with self.lock:
                if self.pending:
                    task = self.pending.pop()
                    self.active[worker] = task
                    return task
                if not self.active:
                    return None
            time.sleep(0.5)

    def advance(self, worker: int, start: int) -> int:
        """Record progress and return the (possibly shrunk) end of this worker's range."""
        with self.lock:
            task = self.active[worker]
            task[0] = start
            idle = self.workers - len(self.active) - len(self.pending)
            if idle > 0 and task[1] - start > 2000:
                mid = (start + task[1]) // 2
                self.pending.append([mid, task[1]])
                task[1] = mid
            return task[1]

    def finish(self, worker: int) -> None:
        with self.lock:
            self.active.pop(worker, None)

    def fail(self, worker: int) -> None:
        with self.lock:
            task = self.active.pop(worker, None)
            if task is not None:
                self.failed.append(task)

    def snapshot(self) -> list[list[int]]:
        with self.lock:
            return (
                [list(t) for t in self.pending]
                + [list(t) for t in self.active.values()]
                + [list(t) for t in self.failed]
            )


def worker_loop(worker: int, planner: Planner, run_tag: str) -> None:
    try:
        fetch_ranges(worker, planner, run_tag)
    except Exception as exc:
        print(f"worker {worker} stopped: {type(exc).__name__}: {exc}", flush=True)
        planner.fail(worker)


def fetch_ranges(worker: int, planner: Planner, run_tag: str) -> None:
    path = RAW / f"part-{run_tag}-{worker:02d}.jsonl.gz"
    with gzip.open(path, "at", encoding="utf-8") as out:
        while True:
            task = planner.take(worker)
            if task is None:
                return
            start, end = task
            while True:
                page = fetch(None if start <= 0 else start - 1)
                rows = page.get("results") or []
                stamps = [int(r["lastRefresh"]) for r in rows]
                inside = [r for r, ts in zip(rows, stamps) if ts < end]
                for rec in inside:
                    out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                with planner.lock:
                    planner.records += len(inside)
                    planner.pages += 1
                token = (page.get("pagination") or {}).get("token")
                if not rows or not token or stamps[-1] >= end or len(rows) < PAGE:
                    break
                last = stamps[-1]
                if stamps[0] == last:
                    with planner.lock:
                        planner.tie_pages += 1
                    last += 1
                start = last
                end = planner.advance(worker, start)
            out.flush()
            planner.finish(worker)


def cmd_download(args: argparse.Namespace) -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    if STATE.exists() and not args.fresh:
        state = json.loads(STATE.read_text(encoding="utf-8"))
        ranges = state["ranges"]
        print(f"resume: {len(ranges)} ranges left", flush=True)
    else:
        for old in RAW.glob("part-*.jsonl.gz"):
            old.unlink()
        end = int(time.time() * 1000) + 86_400_000
        ranges = [[0, end]]
    if not ranges:
        print("nothing left to download", flush=True)
        return

    planner = Planner(ranges, args.workers)
    run_tag = time.strftime("%Y%m%d%H%M%S")
    threads = [
        threading.Thread(target=worker_loop, args=(i, planner, run_tag), daemon=True)
        for i in range(args.workers)
    ]
    for thread in threads:
        thread.start()
    began = time.time()
    while any(t.is_alive() for t in threads):
        time.sleep(30)
        STATE.write_text(json.dumps({"ranges": planner.snapshot()}), encoding="utf-8")
        rate = planner.records / max(1.0, time.time() - began)
        print(
            f"records {planner.records} pages {planner.pages} "
            f"ranges {len(planner.snapshot())} {rate:.0f}/s tie_pages {planner.tie_pages}",
            flush=True,
        )
    left = planner.snapshot()
    STATE.write_text(json.dumps({"ranges": left}), encoding="utf-8")
    if left:
        print(f"stopped with {len(left)} ranges left; run download again to resume", flush=True)
        sys.exit(1)
    print(f"done: {planner.records} records, {planner.pages} pages, {time.time() - began:.0f}s", flush=True)


def iter_raw():
    for path in sorted(RAW.glob("part-*.jsonl.gz")):
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    yield json.loads(line)


def cmd_build(args: argparse.Namespace) -> None:
    latest: dict[str, int] = {}
    for rec in iter_raw():
        ts = int(rec["lastRefresh"])
        oid = rec["objectId"]
        if latest.get(oid, -1) < ts:
            latest[oid] = ts
    print(f"unique publications in API: {len(latest)}", flush=True)

    tmp = DATA / "rebuilt.unsorted.jsonl"
    index: list[tuple[int, str, int, int]] = []
    emitted: set[str] = set()
    with tmp.open("wb") as out:
        for rec in iter_raw():
            oid = rec["objectId"]
            ts = int(rec["lastRefresh"])
            if ts != latest[oid] or oid in emitted or not keep(rec):
                continue
            emitted.add(oid)
            data = (to_line(rec) + "\n").encode("utf-8")
            index.append((ts, oid, out.tell(), len(data)))
            out.write(data)
    index.sort()
    with tmp.open("rb") as src, REBUILT.open("wb") as dst:
        for _, _, offset, size in index:
            src.seek(offset)
            dst.write(src.read(size))
    tmp.unlink()
    print(f"kept {len(index)} publications -> {REBUILT}", flush=True)


def line_digests(path: Path) -> dict[str, tuple[int, str]]:
    out: dict[str, tuple[int, str]] = {}
    with path.open("rb") as handle:
        for pos, line in enumerate(handle):
            line = line.rstrip(b"\r\n")
            if not line:
                continue
            oid = json.loads(line)["objectId"]
            out[oid] = (pos, hashlib.md5(line).hexdigest())
    return out


def cmd_compare(args: argparse.Namespace) -> None:
    COMPARE.mkdir(parents=True, exist_ok=True)
    ref = line_digests(Path(args.reference))
    new = line_digests(REBUILT)
    only_ref = sorted(set(ref) - set(new), key=lambda o: ref[o][0])
    only_new = sorted(set(new) - set(ref), key=lambda o: new[o][0])
    common = [o for o in sorted(set(ref) & set(new), key=lambda o: ref[o][0])]
    changed = [o for o in common if ref[o][1] != new[o][1]]
    in_order = sum(1 for a, b in zip(common, common[1:]) if new[a][0] < new[b][0])

    interesting = set(only_ref) | set(only_new) | set(changed)
    api: dict[str, dict] = {}
    for rec in iter_raw():
        oid = rec["objectId"]
        if oid in interesting:
            prev = api.get(oid)
            if prev is None or int(prev["lastRefresh"]) <= int(rec["lastRefresh"]):
                api[oid] = rec

    reasons = Counter()
    for oid in only_ref:
        rec = api.get(oid)
        if rec is None:
            reasons["not in API any more"] += 1
            continue
        for field, ok in (
            ("year", rec.get("year") is not None),
            ("abstracts", bool(rec.get("abstracts"))),
            ("keywords", bool(rec.get("keywords"))),
            ("authors", bool(rec.get("authors"))),
        ):
            if not ok:
                reasons[f"API now has empty {field}"] += 1

    ref_rows: dict[str, dict] = {}
    if changed:
        wanted = set(changed)
        with Path(args.reference).open("rb") as handle:
            for line in handle:
                rec = json.loads(line)
                if rec["objectId"] in wanted:
                    ref_rows[rec["objectId"]] = rec
    changed_fields = Counter()
    for oid in changed:
        new_rec = json.loads(to_line(api[oid]))
        old_rec = ref_rows[oid]
        diff = [k for k in TOP_KEYS if old_rec.get(k) != new_rec.get(k)]
        changed_fields[",".join(diff) or "key order only"] += 1

    def refresh_days(ids: list[str]) -> Counter:
        days = Counter()
        for oid in ids:
            rec = api.get(oid)
            if rec is not None:
                days[time.strftime("%Y-%m-%d", time.gmtime(int(rec["lastRefresh"]) / 1000))] += 1
        return days

    report = {
        "reference_records": len(ref),
        "rebuilt_records": len(new),
        "common": len(common),
        "identical_lines": len(common) - len(changed),
        "changed_lines": len(changed),
        "only_in_reference": len(only_ref),
        "only_in_rebuilt": len(only_new),
        "common_pairs_in_same_order": f"{in_order}/{max(0, len(common) - 1)}",
        "only_in_reference_reasons": dict(reasons),
        "changed_fields": dict(changed_fields.most_common()),
        "refresh_day_only_in_rebuilt": dict(sorted(refresh_days(only_new).items())),
        "refresh_day_only_in_reference": dict(sorted(refresh_days(only_ref).items())),
        "refresh_day_changed": dict(sorted(refresh_days(changed).items())),
    }
    (COMPARE / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    for name, ids in (("only_in_reference", only_ref), ("only_in_rebuilt", only_new), ("changed", changed)):
        (COMPARE / f"{name}.txt").write_text("\n".join(ids) + ("\n" if ids else ""), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    dl = sub.add_parser("download", help="fetch every publication from the API into data/radon/raw")
    dl.add_argument("--workers", type=int, default=6)
    dl.add_argument("--fresh", action="store_true", help="discard earlier raw parts and start over")
    dl.set_defaults(func=cmd_download)
    bd = sub.add_parser("build", help="filter raw records into data/radon/publications_rebuilt.jsonl")
    bd.set_defaults(func=cmd_build)
    cp = sub.add_parser("compare", help="compare the rebuilt file with a reference JSONL")
    cp.add_argument("--reference", default=str(Path.home() / "Downloads" / "publications.jsonl"))
    cp.set_defaults(func=cmd_compare)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()

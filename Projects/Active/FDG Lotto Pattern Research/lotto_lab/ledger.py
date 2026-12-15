"""Append-only, hash-chained prediction ledger for prospective (truly out-of-sample)
testing.

Each line is one JSON entry whose `entry_sha256` covers its full content plus the
previous entry's hash, so changing, deleting or reordering any past entry breaks
the chain from that point on. Git history adds an external timestamp.
Predictions are only valid if written before the official draw time.
"""
from __future__ import annotations

import hashlib
import json
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

GENESIS = "0" * 64
MANILA = timezone(timedelta(hours=8))
DRAW_TIME_LOCAL = time(21, 0)


def canonical(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def entry_hash(entry: dict) -> str:
    body = {k: v for k, v in entry.items() if k != "entry_sha256"}
    return hashlib.sha256(canonical(body)).hexdigest()


def read(path: str | Path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]


def append(path: str | Path, entry: dict) -> dict:
    entries = read(path)
    e = dict(entry)
    e["seq"] = len(entries) + 1
    e["prev_sha256"] = entries[-1]["entry_sha256"] if entries else GENESIS
    e["entry_sha256"] = entry_hash(e)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(e, sort_keys=True, ensure_ascii=False) + "\n")
    return e


def draw_cutoff_utc(target: date) -> datetime:
    return datetime.combine(target, DRAW_TIME_LOCAL, tzinfo=MANILA).astimezone(timezone.utc)


def verify(path: str | Path) -> dict:
    entries = read(path)
    problems = []
    prev = GENESIS
    for i, e in enumerate(entries, start=1):
        if e.get("seq") != i:
            problems.append(f"entry {i}: seq {e.get('seq')} out of order")
        if e.get("prev_sha256") != prev:
            problems.append(f"entry {i}: prev_sha256 does not match entry {i - 1}")
        if entry_hash(e) != e.get("entry_sha256"):
            problems.append(f"entry {i}: content does not match its entry_sha256 (altered)")
        if e.get("kind") == "prediction":
            created = datetime.fromisoformat(e["created_at_utc"])
            if created >= draw_cutoff_utc(date.fromisoformat(e["target_draw_date"])):
                problems.append(f"entry {i}: prediction created at/after the draw time (late, invalid)")
        prev = e.get("entry_sha256", "")
    return {"n_entries": len(entries), "ok": not problems, "problems": problems,
            "head_sha256": prev if entries else GENESIS}


def prediction_entry(target: date, method_key: str, family: str, params: dict, tickets: list[list[int]],
                     pi: list[float] | None, dataset_version: str, dataset_sha256: str, cutoff_draw: str,
                     code_sha256: str, seed: int, selection_basis: str) -> dict:
    return {"kind": "prediction", "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "target_draw_date": target.isoformat(), "method": method_key, "family": family, "params": params,
            "tickets": tickets, "inclusion_probabilities": pi, "dataset_version": dataset_version,
            "dataset_sha256": dataset_sha256, "data_cutoff_draw_date": cutoff_draw, "code_sha256": code_sha256,
            "seed": seed, "selection_basis": selection_basis,
            "label": "Candidate combination. Same jackpot probability as any other valid ticket: 1 in 40,475,358."}


def result_entry(target: date, numbers: list[int], source_url: str, dataset_sha256: str | None) -> dict:
    return {"kind": "result", "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "target_draw_date": target.isoformat(), "numbers_published_order": numbers,
            "source_url": source_url, "dataset_sha256": dataset_sha256}


def score_entries(path: str | Path, target: date, numbers: list[int]) -> list[dict]:
    drawn = set(numbers)
    out = []
    for e in read(path):
        if e.get("kind") == "prediction" and e["target_draw_date"] == target.isoformat():
            m = [len(drawn & set(t)) for t in e["tickets"]]
            out.append({"kind": "score", "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "target_draw_date": target.isoformat(), "prediction_seq": e["seq"],
                        "prediction_sha256": e["entry_sha256"], "method": e["method"], "matches_per_ticket": m,
                        "total_matches": int(sum(m)), "expected_total_matches": len(m) * 36 / 58})
    return out

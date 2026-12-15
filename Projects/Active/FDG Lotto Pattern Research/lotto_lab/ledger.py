"""Append-only, hash-chained prediction ledger for prospective (truly out-of-sample)
testing.

Each line is one JSON entry whose `entry_sha256` covers its full content plus the
previous entry's hash, so changing, deleting or reordering any past entry breaks
the chain from that point on.

What the chain alone cannot show: that the LAST entries were not removed, or that
a self-reported `created_at_utc` is true. Both need an external record: commit and
push the ledger to GitHub before the draw and put the head hash and entry count in
the commit message; `verify(expected_head=..., expected_n=...)` then detects
truncation, and the GitHub push time is independent evidence of timing.
Predictions are only valid if written before the official draw time; late ones are
flagged by `verify` and excluded from scoring.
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


def parse_utc(ts: str) -> datetime:
    """Timezone-aware timestamp; a naive one is ambiguous and rejected."""
    t = datetime.fromisoformat(ts)
    if t.tzinfo is None:
        raise ValueError(f"timestamp without timezone: {ts!r}")
    return t


def is_late(e: dict) -> bool:
    """True if a prediction was created at/after its draw time, or its time cannot be read."""
    try:
        return parse_utc(e["created_at_utc"]) >= draw_cutoff_utc(date.fromisoformat(e["target_draw_date"]))
    except (KeyError, TypeError, ValueError):
        return True


def verify(path: str | Path, expected_head: str | None = None, expected_n: int | None = None) -> dict:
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
        try:
            parse_utc(e.get("created_at_utc", ""))
        except (TypeError, ValueError) as err:
            problems.append(f"entry {i}: unreadable created_at_utc ({err})")
        if e.get("kind") == "prediction" and is_late(e):
            problems.append(f"entry {i}: prediction created at/after the draw time (late, invalid, not scored)")
        prev = e.get("entry_sha256", "")
    head = prev if entries else GENESIS
    if expected_n is not None and len(entries) < expected_n:
        problems.append(f"ledger has {len(entries)} entries, externally recorded {expected_n}: entries were removed")
    if expected_head is not None and expected_n is not None and len(entries) >= expected_n:
        if entries[expected_n - 1]["entry_sha256"] != expected_head:
            problems.append(f"entry {expected_n} does not match the externally recorded head hash")
    return {"n_entries": len(entries), "ok": not problems, "problems": problems, "head_sha256": head}


def validate_numbers(numbers: list[int], n_numbers: int = 58, k_drawn: int = 6) -> list[int]:
    nums = [int(x) for x in numbers]
    if len(nums) != k_drawn or len(set(nums)) != k_drawn or min(nums) < 1 or max(nums) > n_numbers:
        raise ValueError(f"an official result is {k_drawn} distinct numbers from 1-{n_numbers}, got {numbers}")
    return nums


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
    numbers = validate_numbers(numbers)
    return {"kind": "result", "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "target_draw_date": target.isoformat(), "numbers_published_order": numbers,
            "source_url": source_url, "dataset_sha256": dataset_sha256}


def score_entries(path: str | Path, target: date, numbers: list[int]) -> list[dict]:
    drawn = set(validate_numbers(numbers))
    out = []
    for e in read(path):
        if e.get("kind") == "prediction" and e["target_draw_date"] == target.isoformat():
            if is_late(e):
                out.append({"kind": "score_excluded", "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                            "target_draw_date": target.isoformat(), "prediction_seq": e["seq"],
                            "prediction_sha256": e["entry_sha256"], "method": e.get("method"),
                            "reason": "prediction created at/after the draw time"})
                continue
            m = [len(drawn & set(t)) for t in e["tickets"]]
            out.append({"kind": "score", "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "target_draw_date": target.isoformat(), "prediction_seq": e["seq"],
                        "prediction_sha256": e["entry_sha256"], "method": e["method"], "matches_per_ticket": m,
                        "total_matches": int(sum(m)), "expected_total_matches": len(m) * 36 / 58})
    return out

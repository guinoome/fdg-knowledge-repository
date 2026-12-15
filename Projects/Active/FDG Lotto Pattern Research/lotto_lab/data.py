"""Raw-archive ingestion, validation and the canonical dataset.

Rules:
- The raw table is never modified. Every canonical row keeps its raw line index.
- Nothing is silently corrected: a row that fails validation is reported as an
  ERROR issue and excluded from the canonical dataset, with the reason recorded.
"""
from __future__ import annotations

import csv
import hashlib
import io
import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path

import numpy as np

from .game import GameSpec

RAW_HEADER = ["LOTTO GAME", "COMBINATIONS", "DRAW DATE", "JACKPOT (PHP)", "WINNERS"]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

CANONICAL_COLUMNS = [
    "game_id", "draw_id", "draw_date", "weekday", "rule_version",
    "number_1", "number_2", "number_3", "number_4", "number_5", "number_6",
    "sorted_combination", "bonus_number", "jackpot_php", "jackpot_winners",
    "source_url", "source_table_sha256", "raw_row_index", "retrieved_at",
    "verification_status", "notes",
]


@dataclass
class Draw:
    draw_id: str
    draw_date: date
    numbers: tuple[int, ...]          # published order, as in the raw archive
    jackpot_php: Decimal | None
    winners: int | None
    raw_index: int                    # 1-based data-row index in the raw table
    raw_game: str
    notes: list[str] = field(default_factory=list)

    @property
    def sorted_numbers(self) -> tuple[int, ...]:
        return tuple(sorted(self.numbers))

    @property
    def weekday(self) -> str:
        return WEEKDAYS[self.draw_date.weekday()]


@dataclass
class Issue:
    severity: str        # ERROR | WARN | INFO
    code: str
    raw_index: int | None
    draw_id: str | None
    message: str

    def as_dict(self) -> dict:
        return self.__dict__.copy()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: str | Path) -> str:
    return sha256_bytes(Path(path).read_bytes())


def read_raw_table(path: str | Path) -> tuple[list[str], list[list[str]]]:
    text = Path(path).read_text(encoding="utf-8")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    rows = [ln.split("\t") for ln in lines]
    return rows[0], rows[1:]


_COMBO = re.compile(r"^\d{1,2}(-\d{1,2})+$")
_DATE = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})$")   # M/D/YYYY as published by PCSO
_MONEY = re.compile(r"^\d{1,3}(,\d{3})*(\.\d+)?$|^\d+(\.\d+)?$")


def parse_rows(header: list[str], rows: list[list[str]], game: GameSpec,
               expected_game_label: str) -> tuple[list[Draw], list[Issue]]:
    issues: list[Issue] = []
    if header != RAW_HEADER:
        issues.append(Issue("ERROR", "HEADER_MISMATCH", None, None,
                            f"raw header {header!r} != expected {RAW_HEADER!r}"))
    draws: list[Draw] = []
    for i, r in enumerate(rows, start=1):
        if len(r) != 5:
            issues.append(Issue("ERROR", "COLUMN_COUNT", i, None, f"{len(r)} columns: {r!r}"))
            continue
        g, combo, d, jp, w = (c.strip() for c in r)
        if g != expected_game_label:
            issues.append(Issue("ERROR", "GAME_LABEL", i, None, f"game label {g!r}"))
            continue
        m = _DATE.match(d)
        if not m:
            issues.append(Issue("ERROR", "DATE_FORMAT", i, None, f"unparseable date {d!r}"))
            continue
        try:
            dd = date(int(m.group(3)), int(m.group(1)), int(m.group(2)))
        except ValueError as e:
            issues.append(Issue("ERROR", "DATE_INVALID", i, None, f"{d!r}: {e}"))
            continue
        draw_id = f"{game.game_id}-{dd.isoformat()}"
        if not _COMBO.match(combo):
            issues.append(Issue("ERROR", "COMBINATION_FORMAT", i, draw_id, f"combination {combo!r}"))
            continue
        nums = tuple(int(x) for x in combo.split("-"))
        jackpot = None
        if _MONEY.match(jp):
            try:
                jackpot = Decimal(jp.replace(",", ""))
            except InvalidOperation:
                jackpot = None
        if jackpot is None:
            issues.append(Issue("WARN", "JACKPOT_FORMAT", i, draw_id, f"jackpot {jp!r} kept as missing"))
        winners = int(w) if w.isdigit() else None
        if winners is None:
            issues.append(Issue("WARN", "WINNERS_FORMAT", i, draw_id, f"winners {w!r} kept as missing"))
        draws.append(Draw(draw_id, dd, nums, jackpot, winners, i, g))
    return draws, issues


def validate(draws: list[Draw], game: GameSpec) -> tuple[list[Draw], list[Issue]]:
    """Return (accepted draws in draw-date order, issues).

    - Invalid rows (count, range, repeated number) are rejected: ERROR.
    - A row identical to an earlier row (same date, numbers, jackpot, winners) is an
      archive duplicate: the later copy is dropped, WARN.
    - Two different results under one date cannot be resolved here: both are
      rejected, ERROR.
    - Rows listed out of date order are placed by their draw date (stable sort),
      WARN; the raw row index is kept so the move is traceable.
    """
    issues: list[Issue] = []
    valid: list[Draw] = []
    for d in draws:
        bad = []
        if len(d.numbers) != game.k_drawn:
            bad.append(f"{len(d.numbers)} numbers, expected {game.k_drawn}")
        if any(n < 1 or n > game.n_numbers for n in d.numbers):
            bad.append(f"number outside 1..{game.n_numbers}: {d.numbers}")
        if len(set(d.numbers)) != len(d.numbers):
            bad.append(f"duplicate number within draw: {d.numbers}")
        if bad:
            for b in bad:
                issues.append(Issue("ERROR", "INVALID_DRAW", d.raw_index, d.draw_id, b))
            continue
        valid.append(d)

    by_date: dict[date, list[Draw]] = {}
    for d in valid:
        by_date.setdefault(d.draw_date, []).append(d)
    keep: list[Draw] = []
    for d in valid:
        group = by_date[d.draw_date]
        if len(group) == 1:
            keep.append(d)
            continue
        first = group[0]
        same = all((x.numbers, x.jackpot_php, x.winners) == (first.numbers, first.jackpot_php, first.winners) for x in group)
        if same:
            if d is first:
                d.notes.append(f"archive lists this row {len(group)} times (raw rows {[x.raw_index for x in group]}); one kept")
                keep.append(d)
            else:
                issues.append(Issue("WARN", "EXACT_DUPLICATE_ROW_DROPPED", d.raw_index, d.draw_id,
                                    f"identical to raw row {first.raw_index}; later copy dropped"))
        else:
            issues.append(Issue("ERROR", "CONFLICTING_RESULTS_SAME_DATE", d.raw_index, d.draw_id,
                                f"raw rows {[x.raw_index for x in group]} give different results for one date; all rejected"))

    for a, b in zip(keep, keep[1:]):
        if b.draw_date < a.draw_date:
            issues.append(Issue("WARN", "ARCHIVE_ORDER_NOT_CHRONOLOGICAL", b.raw_index, b.draw_id,
                                f"listed after {a.draw_id} (raw row {a.raw_index}); placed by draw date"))
            b.notes.append(f"archive lists this row after {a.draw_date}; placed by draw date")
    accepted = sorted(keep, key=lambda d: d.draw_date)

    # Jackpot behaviour: with no winner the jackpot should not fall at the next draw.
    for a, b in zip(accepted, accepted[1:]):
        if a.jackpot_php is None or b.jackpot_php is None or a.winners is None:
            continue
        if a.winners == 0 and b.jackpot_php < a.jackpot_php:
            issues.append(Issue("WARN", "JACKPOT_DECREASE_NO_WINNER", b.raw_index, b.draw_id,
                                f"jackpot fell from {a.jackpot_php} to {b.jackpot_php} with no winner on {a.draw_date}"
                                " (possible prize-rule change; recorded, not corrected)"))

    combos = Counter(d.sorted_numbers for d in accepted)
    for combo, c in combos.items():
        if c > 1:
            ids = [d.draw_id for d in accepted if d.sorted_numbers == combo]
            issues.append(Issue("INFO", "REPEATED_COMBINATION", None, ids[0],
                                f"combination {combo} drawn {c} times: {ids}"))
    return accepted, issues


def schedule_periods(draws: list[Draw], window_days: int = 60, min_hits: int = 5) -> list[dict]:
    """Infer draw-schedule periods from the weekdays actually used.

    A weekday is *regular* from its first appearance that is followed by at least
    `min_hits` appearances (itself included) within `window_days`, until its last
    appearance preceded by as many. Periods split wherever the regular weekday set
    changes; periods with no draws (suspensions) are dropped and identical
    neighbours merged. Weekdays that never become regular are off-schedule draws.
    This is inference from the archive, not an official rule document.
    """
    if not draws:
        return []
    first, last = draws[0].draw_date, draws[-1].draw_date
    span: dict[str, tuple[date, date]] = {}
    for wd in WEEKDAYS:
        ds = [d.draw_date for d in draws if d.weekday == wd]
        fwd = [x for x in ds if sum(1 for y in ds if 0 <= (y - x).days <= window_days) >= min_hits]
        bwd = [x for x in ds if sum(1 for y in ds if 0 <= (x - y).days <= window_days) >= min_hits]
        if fwd and bwd:
            s, e = fwd[0], bwd[-1]
            # a weekday that is regular from the first (or to the last) week spans the whole edge
            span[wd] = (first if (s - first).days < 7 else s, last if (last - e).days < 7 else e)
    cuts = {first, last + timedelta(days=1)}
    for s, e in span.values():
        if first < s <= last:
            cuts.add(s)
        if first <= e < last:
            cuts.add(e + timedelta(days=1))
    cuts_sorted = sorted(cuts)
    raw_periods = []
    for lo, nxt in zip(cuts_sorted, cuts_sorted[1:]):
        hi = nxt - timedelta(days=1)
        wds = [wd for wd in WEEKDAYS if wd in span and span[wd][0] <= lo and span[wd][1] >= hi]
        inside = [d for d in draws if lo <= d.draw_date <= hi]
        if not inside:
            continue
        if raw_periods and raw_periods[-1]["weekdays"] == wds:
            raw_periods[-1]["_hi"] = hi
            raw_periods[-1]["_draws"] += inside
        else:
            raw_periods.append({"weekdays": wds, "_lo": lo, "_hi": hi, "_draws": list(inside)})
    out = []
    for p in raw_periods:
        ds = p["_draws"]
        out.append({"weekdays": p["weekdays"], "first_draw": ds[0].draw_date.isoformat(),
                    "last_draw": ds[-1].draw_date.isoformat(), "n_draws": len(ds)})
    return out


def assign_rule_versions(draws: list[Draw], periods: list[dict], game: GameSpec) -> dict[str, str]:
    out = {}
    for pi, p in enumerate(periods, start=1):
        label = f"{game.game_id}-S{pi}-{'-'.join(w.upper() for w in p['weekdays'])}"
        p["rule_version"] = label
        lo, hi = date.fromisoformat(p["first_draw"]), date.fromisoformat(p["last_draw"])
        for d in draws:
            if lo <= d.draw_date <= hi:
                out[d.draw_id] = label
    return out


def off_schedule_draws(draws: list[Draw], periods: list[dict]) -> list[Issue]:
    issues = []
    for p in periods:
        lo, hi = date.fromisoformat(p["first_draw"]), date.fromisoformat(p["last_draw"])
        for d in draws:
            if lo <= d.draw_date <= hi and d.weekday not in p["weekdays"]:
                issues.append(Issue("WARN", "OFF_SCHEDULE_WEEKDAY", d.raw_index, d.draw_id,
                                    f"draw on {d.weekday}, outside period schedule {p['weekdays']}"))
    return issues


def missing_scheduled_dates(draws: list[Draw], periods: list[dict]) -> list[dict]:
    """Scheduled weekdays with no published draw (holidays, suspensions, or gaps)."""
    have = {d.draw_date for d in draws}
    missing = []
    for p in periods:
        lo, hi = date.fromisoformat(p["first_draw"]), date.fromisoformat(p["last_draw"])
        cur = lo
        while cur <= hi:
            if WEEKDAYS[cur.weekday()] in p["weekdays"] and cur not in have:
                missing.append(cur)
            cur += timedelta(days=1)
    # collapse into runs of consecutive scheduled misses
    runs: list[dict] = []
    for m in missing:
        if runs and (m - runs[-1]["_last"]).days <= 7:
            runs[-1]["_last"] = m
            runs[-1]["n_missed"] += 1
        else:
            runs.append({"from": m, "_last": m, "n_missed": 1})
    return [{"from": r["from"].isoformat(), "to": r["_last"].isoformat(), "n_missed": r["n_missed"]} for r in runs]


def jackpot_events(draws: list[Draw]) -> list[dict]:
    ev = []
    for i, d in enumerate(draws):
        if d.winners and d.winners > 0:
            nxt = draws[i + 1].jackpot_php if i + 1 < len(draws) else None
            ev.append({"draw_id": d.draw_id, "draw_date": d.draw_date.isoformat(),
                       "combination": "-".join(f"{n:02d}" for n in d.sorted_numbers),
                       "jackpot_php": str(d.jackpot_php), "winners": d.winners,
                       "next_draw_jackpot_php": str(nxt) if nxt is not None else None})
    return ev


def canonical_csv(draws: list[Draw], rule_versions: dict[str, str], game: GameSpec,
                  source_url: str, source_sha: str, retrieved_at: str) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CANONICAL_COLUMNS)
    for d in draws:
        w.writerow([
            game.game_id, d.draw_id, d.draw_date.isoformat(), d.weekday, rule_versions.get(d.draw_id, ""),
            *d.numbers,
            "-".join(f"{n:02d}" for n in d.sorted_numbers), "",
            "" if d.jackpot_php is None else f"{d.jackpot_php:.2f}",
            "" if d.winners is None else d.winners,
            source_url, source_sha, d.raw_index, retrieved_at,
            "OFFICIAL_ARCHIVE_CAPTURED", "; ".join(d.notes),
        ])
    return buf.getvalue()


@dataclass
class Dataset:
    draws: np.ndarray        # (n, k) int16, published order, 1-based numbers
    dates: list[date]
    draw_ids: list[str]
    jackpot_php: list[float | None]
    winners: list[int | None]
    sha256: str

    @property
    def n(self) -> int:
        return len(self.dates)


def load_canonical(path: str | Path) -> Dataset:
    raw = Path(path).read_bytes()
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    draws = np.array([[int(r[f"number_{j}"]) for j in range(1, 7)] for r in rows], dtype=np.int16)
    return Dataset(
        draws=draws,
        dates=[date.fromisoformat(r["draw_date"]) for r in rows],
        draw_ids=[r["draw_id"] for r in rows],
        jackpot_php=[float(r["jackpot_php"]) if r["jackpot_php"] else None for r in rows],
        winners=[int(r["jackpot_winners"]) if r["jackpot_winners"] != "" else None for r in rows],
        sha256=sha256_bytes(raw),
    )

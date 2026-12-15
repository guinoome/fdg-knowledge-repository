"""Workstream A: data integrity checks."""
from datetime import date, timedelta

import numpy as np

from lotto_lab import data as dt

HDR = dt.RAW_HEADER
G = "Ultra Lotto 6/58"


def row(combo, d, jp="50,000,000.00", w="0"):
    return [G, combo, d, jp, w]


def test_parse_keeps_published_order(game):
    draws, issues = dt.parse_rows(HDR, [row("26-10-05-24-49-12", "1/3/2016")], game, G)
    assert not issues
    assert draws[0].numbers == (26, 10, 5, 24, 49, 12)
    assert draws[0].sorted_numbers == (5, 10, 12, 24, 26, 49)
    assert draws[0].draw_date == date(2016, 1, 3)
    assert draws[0].draw_id == "PCSO-UL658-2016-01-03"


def test_parse_rejects_malformed_rows(game):
    rows = [row("26-10-05-24-49", "1/3/2016"), row("26-10-05-24-49-12", "13/45/2016"),
            ["Grand Lotto 6/55", "01-02-03-04-05-06", "1/5/2016", "1.00", "0"], row("a-b", "1/8/2016")]
    draws, issues = dt.parse_rows(HDR, rows, game, G)
    codes = sorted(i.code for i in issues)
    assert codes == ["COMBINATION_FORMAT", "DATE_INVALID", "GAME_LABEL"]
    accepted, v = dt.validate(draws, game)        # the 5-number row parses but fails validation
    assert accepted == [] and [i.code for i in v] == ["INVALID_DRAW"]


def test_validate_flags_each_defect(game):
    rows = [row("01-02-03-04-05-59", "1/3/2016"), row("01-02-03-04-05-05", "1/8/2016"),
            row("01-02-03-04-05-06", "1/10/2016"), row("07-08-09-10-11-12", "1/10/2016"),
            row("13-14-15-16-17-18", "1/15/2016")]
    draws, _ = dt.parse_rows(HDR, rows, game, G)
    accepted, issues = dt.validate(draws, game)
    msgs = " | ".join(i.message for i in issues if i.severity == "ERROR")
    assert "outside 1..58" in msgs and "duplicate number" in msgs and "different results for one date" in msgs
    assert [d.raw_index for d in accepted] == [5]          # both conflicting 1/10 rows rejected


def test_exact_duplicate_row_is_dropped_once(game):
    rows = [row("34-44-13-30-29-54", "10/25/2019"), row("34-44-13-30-29-54", "10/25/2019"),
            row("06-03-39-38-43-34", "10/27/2019")]
    draws, _ = dt.parse_rows(HDR, rows, game, G)
    accepted, issues = dt.validate(draws, game)
    assert [d.raw_index for d in accepted] == [1, 3]
    assert [i.code for i in issues] == ["EXACT_DUPLICATE_ROW_DROPPED"]
    assert "2 times" in accepted[0].notes[0]


def test_out_of_order_rows_are_placed_by_date_and_logged(game):
    rows = [row("01-02-03-04-05-06", "9/7/2021", "96,586,921.40"), row("07-08-09-10-11-12", "9/12/2021", "105,502,286.00"),
            row("13-14-15-16-17-18", "9/10/2021", "101,205,716.80"), row("19-20-21-22-23-24", "9/14/2021", "109,973,786.00")]
    draws, _ = dt.parse_rows(HDR, rows, game, G)
    accepted, issues = dt.validate(draws, game)
    assert [d.raw_index for d in accepted] == [1, 3, 2, 4]
    assert [i.code for i in issues] == ["ARCHIVE_ORDER_NOT_CHRONOLOGICAL"]   # and no false jackpot warning


def test_jackpot_decrease_is_warned_not_corrected(game):
    rows = [row("01-02-03-04-05-06", "1/3/2016", "60,000,000.00", "0"),
            row("07-08-09-10-11-12", "1/8/2016", "49,500,000.00", "0")]
    draws, _ = dt.parse_rows(HDR, rows, game, G)
    accepted, issues = dt.validate(draws, game)
    assert [i.code for i in issues] == ["JACKPOT_DECREASE_NO_WINNER"]
    assert str(accepted[1].jackpot_php) == "49500000.00"


def _synthetic(start, n, weekdays):
    out, d = [], start
    while len(out) < n:
        if dt.WEEKDAYS[d.weekday()] in weekdays:
            out.append(d)
        d += timedelta(days=1)
    return out


def test_schedule_period_inference(game):
    dates = _synthetic(date(2016, 1, 1), 60, {"Fri", "Sun"})
    dates += _synthetic(dates[-1] + timedelta(days=1), 90, {"Tue", "Fri", "Sun"})
    rows = [row("01-02-03-04-05-06", f"{d.month}/{d.day}/{d.year}") for d in dates]
    draws, _ = dt.parse_rows(HDR, rows, game, G)
    acc, _ = dt.validate(draws, game)
    periods = dt.schedule_periods(acc)
    assert [p["weekdays"] for p in periods] == [["Fri", "Sun"], ["Tue", "Fri", "Sun"]]
    assert sum(p["n_draws"] for p in periods) == 150
    assert dt.missing_scheduled_dates(acc, periods) == []


def test_canonical_roundtrip_and_checksum(game, tmp_path):
    rows = [row("26-10-05-24-49-12", "1/3/2016"), row("38-35-33-08-49-52", "1/8/2016", "50,000,000.00", "1")]
    draws, _ = dt.parse_rows(HDR, rows, game, G)
    acc, _ = dt.validate(draws, game)
    text = dt.canonical_csv(acc, {}, game, "https://example.invalid", "abc", "2026-12-16T00:00:00Z")
    p = tmp_path / "d.csv"
    p.write_text(text, encoding="utf-8", newline="")
    ds = dt.load_canonical(p)
    assert ds.draws.tolist() == [[26, 10, 5, 24, 49, 12], [38, 35, 33, 8, 49, 52]]
    assert ds.winners == [0, 1]
    assert ds.sha256 == dt.sha256_bytes(text.encode())
    assert dt.canonical_csv(acc, {}, game, "https://example.invalid", "abc", "2026-12-16T00:00:00Z") == text

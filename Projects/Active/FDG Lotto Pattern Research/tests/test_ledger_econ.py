import json
from datetime import date, datetime, timedelta, timezone

import pytest

from lotto_lab import economics as ec
from lotto_lab import ledger as lg


def _pred(target, tickets):
    return lg.prediction_entry(target, "hot:w=all,beta=0.1", "hot", {}, tickets, None, "DS", "sha", "2026-12-15",
                               "code", 1, "test")


def test_ledger_chain_and_tamper_detection(tmp_path):
    p = tmp_path / "ledger.jsonl"
    target = date.today() + timedelta(days=3)
    lg.append(p, _pred(target, [[1, 2, 3, 4, 5, 6]]))
    lg.append(p, _pred(target, [[7, 8, 9, 10, 11, 12]]))
    assert lg.verify(p)["ok"]
    lines = p.read_text().splitlines()
    e = json.loads(lines[0])
    e["tickets"] = [[1, 2, 3, 4, 5, 7]]                         # silently change an old prediction
    p.write_text(json.dumps(e) + "\n" + lines[1] + "\n")
    v = lg.verify(p)
    assert not v["ok"] and any("altered" in x for x in v["problems"])


def test_ledger_detects_deletion(tmp_path):
    p = tmp_path / "ledger.jsonl"
    target = date.today() + timedelta(days=3)
    for t in ([[1, 2, 3, 4, 5, 6]], [[2, 3, 4, 5, 6, 7]], [[3, 4, 5, 6, 7, 8]]):
        lg.append(p, _pred(target, t))
    lines = p.read_text().splitlines()
    p.write_text(lines[0] + "\n" + lines[2] + "\n")
    assert not lg.verify(p)["ok"]


def test_late_prediction_is_flagged(tmp_path):
    p = tmp_path / "ledger.jsonl"
    lg.append(p, _pred(date(2020, 1, 3), [[1, 2, 3, 4, 5, 6]]))
    v = lg.verify(p)
    assert not v["ok"] and "late" in v["problems"][0]


def test_draw_cutoff_is_9pm_manila():
    assert lg.draw_cutoff_utc(date(2026, 12, 18)) == datetime(2026, 12, 18, 13, 0, tzinfo=timezone.utc)


def test_scoring_appends_without_editing(tmp_path):
    p = tmp_path / "ledger.jsonl"
    target = date.today() + timedelta(days=3)
    lg.append(p, _pred(target, [[1, 2, 3, 4, 5, 6], [10, 20, 30, 40, 50, 58]]))
    before = p.read_text().splitlines()[0]
    sc = lg.score_entries(p, target, [1, 2, 3, 30, 41, 42])
    assert sc[0]["matches_per_ticket"] == [3, 1]
    lg.append(p, sc[0])
    assert p.read_text().splitlines()[0] == before and lg.verify(p)["ok"]


def test_economics_components(game):
    pmf = game.match_pmf()
    r = ec.expected_value(game, 700e6, 2e6)
    assert r["ev_by_tier"]["3"] == pytest.approx(pmf[3] * 100)
    solo = ec.tier_value(700e6, pmf[6], 1.0, 0.2, 1e4)
    assert solo == pytest.approx(pmf[6] * 700e6 * 0.8)
    assert ec.tier_value(700e6, pmf[6], 8e6, 0.2, 1e4) < solo          # sharing only lowers value
    be1, be8 = ec.break_even_jackpot(game, 1e6), ec.break_even_jackpot(game, 8e6)
    assert be1 is not None and be8 is not None and be8 > be1
    assert ec.expected_value(game, be1, 1e6)["ev_php"] == pytest.approx(25.0, abs=1e-3)


def test_late_predictions_are_not_scored(tmp_path):
    p = tmp_path / "ledger.jsonl"
    lg.append(p, _pred(date(2020, 1, 3), [[1, 2, 3, 4, 5, 6]]))           # written long after that draw
    sc = lg.score_entries(p, date(2020, 1, 3), [1, 2, 3, 4, 5, 6])
    assert [e["kind"] for e in sc] == ["score_excluded"]


@pytest.mark.parametrize("bad", [[1, 1, 1, 1, 1, 99], [1, 2, 3, 4, 5], [0, 2, 3, 4, 5, 6], [1, 2, 3, 4, 5, 59]])
def test_invalid_official_results_are_rejected(bad):
    with pytest.raises(ValueError):
        lg.result_entry(date(2026, 12, 18), bad, "https://www.pcso.gov.ph/SearchLottoResult.aspx", None)


def test_timestamp_without_timezone_is_flagged_not_crashed(tmp_path):
    p = tmp_path / "ledger.jsonl"
    e = _pred(date.today() + timedelta(days=3), [[1, 2, 3, 4, 5, 6]])
    e["created_at_utc"] = "2026-12-16T10:00:00"                             # naive: ambiguous
    lg.append(p, e)
    v = lg.verify(p)
    assert not v["ok"] and any("timezone" in x for x in v["problems"])


def test_truncation_detected_against_external_head(tmp_path):
    p = tmp_path / "ledger.jsonl"
    target = date.today() + timedelta(days=3)
    for t in ([[1, 2, 3, 4, 5, 6]], [[2, 3, 4, 5, 6, 7]], [[3, 4, 5, 6, 7, 8]]):
        lg.append(p, _pred(target, t))
    head, n = lg.verify(p)["head_sha256"], 3
    assert lg.verify(p, expected_head=head, expected_n=n)["ok"]
    lines = p.read_text().splitlines()
    p.write_text("\n".join(lines[:2]) + "\n")                              # drop the last entry
    assert lg.verify(p)["ok"]                                               # the chain alone cannot see it
    v = lg.verify(p, expected_head=head, expected_n=n)
    assert not v["ok"] and any("removed" in x for x in v["problems"])

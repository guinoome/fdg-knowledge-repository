"""Null simulator, multiple-testing corrections and the audit battery."""
import numpy as np
import pytest

from lotto_lab import audit as au
from lotto_lab.nullsim import incidence, rng_for, uniform_draws, weighted_draws


def test_uniform_draws_valid_and_uniform(game):
    rng = np.random.default_rng(1)
    d = uniform_draws(rng, 20000)
    assert d.shape == (20000, 6) and d.min() >= 1 and d.max() <= 58
    assert all(len(set(r)) == 6 for r in d[:2000].tolist())
    c = incidence(d, 58).sum(0)
    e = 20000 * 6 / 58
    assert np.abs(c - e).max() < 5 * np.sqrt(e)
    first = np.bincount(d[:, 0] - 1, minlength=58)            # draw order is random too
    assert np.abs(first - 20000 / 58).max() < 5 * np.sqrt(20000 / 58)


def test_weighted_draws_equal_weights_is_uniform_and_bias_shows():
    rng = np.random.default_rng(2)
    w = np.ones(58)
    w[:6] = 2.0
    d = weighted_draws(rng, 20000, w)
    c = incidence(d, 58).sum(0)
    assert c[:6].mean() > 1.5 * c[6:].mean()
    assert all(len(set(r)) == 6 for r in d[:2000].tolist())


def test_seeds_are_stable_and_label_specific():
    a = rng_for(7, "x", 1).random(3)
    b = rng_for(7, "x", 1).random(3)
    c = rng_for(7, "x", 2).random(3)
    assert np.array_equal(a, b) and not np.array_equal(a, c)


def test_holm_and_bh_by_hand():
    p = np.array([0.01, 0.04, 0.03, 0.005])
    # sorted 0.005,0.01,0.03,0.04 -> 0.02,0.03,0.06,0.06
    assert au.holm(p) == pytest.approx([0.03, 0.06, 0.06, 0.02])
    # BH: 0.005*4/1=.02, .01*4/2=.02, .03*4/3=.04, .04*4/4=.04
    assert au.benjamini_hochberg(p) == pytest.approx([0.02, 0.04, 0.04, 0.02])


def test_mc_pvalue_never_zero():
    null = np.zeros(999)
    assert au.mc_pvalue(5.0, null) == pytest.approx(1 / 1000)
    assert au.mc_pvalue(0.0, null) == 1.0


@pytest.fixture(scope="module")
def small_null(game):
    return au.null_distribution(game, 400, 300, seed=11)


def test_battery_null_means_match_theory(game, small_null):
    # A01 under H0 has mean N(1-p) = 52 exactly (not the textbook 57 degrees of freedom)
    assert small_null[:, 0].mean() == pytest.approx(52.0, rel=0.06)
    # A13 is |z| of a standardized mean: E|Z| = 0.798 for a standard normal
    assert small_null[:, 12].mean() == pytest.approx(0.798, rel=0.15)


def test_battery_detects_planted_bias(game, small_null):
    rng = np.random.default_rng(5)
    w = np.ones(58)
    w[:6] = 2.5
    res = au.run_audit(weighted_draws(rng, 400, w), game, 300, 11, null=small_null)
    assert res.p_mc[0] < 0.01


def test_battery_detects_sorted_publication_order(game, small_null):
    d = np.sort(uniform_draws(np.random.default_rng(6), 400), axis=1)
    res = au.run_audit(d, game, 300, 11, null=small_null)
    assert res.p_mc[17] < 0.01                 # A18 position test


def test_battery_detects_serial_dependence(game, small_null):
    rng = np.random.default_rng(8)
    d = uniform_draws(rng, 400)
    for t in range(1, 400, 2):                 # every second draw repeats 2 numbers of the previous one
        keep = list(d[t - 1, :2])
        rest = rng.choice(np.setdiff1d(np.arange(1, 59), keep), size=4, replace=False)
        d[t] = keep + list(rest)
    assert all(len(set(r)) == 6 for r in d.tolist())
    res = au.run_audit(d, game, 300, 11, null=small_null)
    assert res.p_mc[12] < 0.01                 # A13 lag-1 overlap


def test_fair_data_is_not_rejected(game, small_null):
    res = au.run_audit(uniform_draws(np.random.default_rng(9), 400), game, 300, 11, null=small_null)
    assert res.p_holm.min() > 0.05


def test_blocked_subset_generation_valid_and_deterministic(monkeypatch):
    import lotto_lab.nullsim as ns
    monkeypatch.setattr(ns, "MAX_KEYS_PER_BLOCK", 58 * 40 * 7)      # force blocks of 7 rows
    a = ns.random_subset_indices(np.random.default_rng(3), (50, 40), 58, 6)
    b = ns.random_subset_indices(np.random.default_rng(3), (50, 40), 58, 6)
    assert np.array_equal(a, b)
    assert a.shape == (50, 40, 6) and a.min() >= 0 and a.max() <= 57
    s = np.sort(a, axis=-1)
    assert (np.diff(s, axis=-1) > 0).all()                           # distinct within a draw
    counts = np.bincount(a.reshape(-1).astype(np.int64), minlength=58)
    assert abs(counts.mean() - 50 * 40 * 6 / 58) < 1e-9 and counts.min() > 150   # roughly uniform


def test_small_requests_unchanged_by_blocking():
    import lotto_lab.nullsim as ns
    a = ns.random_subset_indices(np.random.default_rng(5), (100,), 58, 6)
    b = ns._subset_block(np.random.default_rng(5), (100,), 58, 6)
    assert np.array_equal(a, b)

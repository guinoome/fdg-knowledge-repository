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


def test_confirmatory_rule_requires_beating_uniform():
    """Red-team finding 1: a high M1 z with a negative gain must not count as an edge."""
    from lotto_lab.cli import confirmatory

    def sc(key, fam, m1_obs, z, p):
        m = {"observed": m1_obs, "null_mean": -27.0, "z": z, "p_mc": p}
        return {"key": key, "family": fam, "m1": m, "m2": {"observed": 100.0, "null_mean": 100.0, "z": 0.0, "p_mc": 0.5},
                "halves": {"first": {"m1_z": 2.0, "m2_z": 0.0}, "second": {"m1_z": 2.0, "m2_z": 0.0}}}
    dev = [sc("hot:a", "hot", -10.0, 2.0, 0.02), sc("bayes:a", "bayes", 1.0, 2.0, 0.02)]
    hold = [sc("hot:a", "hot", -11.3, 5.0, 1e-5), sc("bayes:a", "bayes", 3.0, 5.0, 1e-5)]
    c = confirmatory(hold, dev)
    by = {(t["key"], t["metric"]): t for t in c["tests"]}
    assert not by[("hot:a", "m1")]["edge_supported"]            # strong z, but worse than uniform
    assert by[("bayes:a", "m1")]["edge_supported"]               # strong z and a positive gain
    assert c["verdict"] == "EDGE_SUPPORTED_FOR_REVIEW"


def test_rule_power_never_exceeds_single_test_power(game):
    from lotto_lab import power as pw
    null = np.random.default_rng(0).chisquare(52, size=500)          # stand-in A01 null; not used by the rule columns
    r = pw.power_curve(game, 400, 250, null, [0.5], 6, 12, 3, 7, dev_start=100)["results"][0]
    for key in ("hot_all_m1", "hot_all_m2", "bayes_m1", "oracle_m1", "oracle_m2"):
        assert r["power_rule"][key] <= r["power"][key] + 1e-12
    qb, qu = r["oracle_inclusion"]["boosted"], r["oracle_inclusion"]["other"]
    assert abs(6 * qb + 52 * qu - 6) < 1e-9 and qb > 6 / 58 > qu


def test_simulated_heterogeneity_bound_is_monotone(game):
    lo = au.heterogeneity_upper_sim(40.0, game, 400, 3, sims=150, grid=(0.0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4))
    hi = au.heterogeneity_upper_sim(70.0, game, 400, 3, sims=150, grid=(0.0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4))
    assert lo["relative_spread_upper"] is not None and hi["relative_spread_upper"] is not None
    assert hi["relative_spread_upper"] > lo["relative_spread_upper"] >= 0
    assert 0.5 < lo["pl_compression_factor"] < 1.0                   # PL sampling compresses weight differences


def test_bridge_cusum_detects_a_mid_series_shift(game):
    rng = np.random.default_rng(11)
    fair = uniform_draws(rng, 600)
    w = np.ones(58); w[:6] = 3.0
    shifted = np.vstack([uniform_draws(rng, 300), weighted_draws(rng, 300, w)])
    assert au.bridge_cusum(shifted, 58) > au.bridge_cusum(fair, 58) + 1.0

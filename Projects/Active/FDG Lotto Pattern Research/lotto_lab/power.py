"""Does the test harness itself work?

1. Size calibration: on simulated FAIR lotteries, every "beats random" test must
   fire at its nominal rate (5% at alpha = 0.05). If it fired more often, a
   positive finding on real data would mean nothing.
2. Power: on simulated BIASED lotteries (planted ball bias of known size), how
   often does the harness detect it? This gives the minimum detectable effect:
   the size of edge that "no edge found" actually rules out.
"""
from __future__ import annotations

from itertools import permutations
from math import comb

import numpy as np
from scipy.stats import kstest, norm

from .audit import TEST_IDS, Battery, mc_pvalue
from .backtest import log_gain_terms, run_period, _linear_null_moments
from .game import GameSpec
from .nullsim import incidence, rng_for, uniform_draws, weighted_draws
from .strategies import BayesShrink, HotCold, Markov, PairScoring, Recency, Strategy


# ---- size calibration with the real strategy objects -------------------------------
def calibration_strategies() -> list[Strategy]:
    return [HotCold(None, 0.1, +1), HotCold(50, 0.3, -1), Recency(30, 0.1), Markov(50),
            BayesShrink(None), PairScoring(None)]


def calibrate(game: GameSpec, n_draws: int, t_start: int, n_sims: int, K: int, B: int, seed: int,
              progress=None) -> dict:
    rows = []
    t_idx = np.arange(t_start, n_draws)
    for s in range(n_sims):
        rng = rng_for(seed, "calibration-history", s)
        hist = uniform_draws(rng, n_draws, game.n_numbers, game.k_drawn)
        _, scores = run_period(hist, t_idx, calibration_strategies(), game, K, seed + s, B, f"cal{s}")
        for sc in scores:
            rows.append({"sim": s, "key": sc.key,
                         "m1_p_mc": sc.m1["p_mc"] if sc.m1 else None,
                         "m1_p_normal": sc.m1["p_normal"] if sc.m1 else None,
                         "m2_p_mc": sc.m2["p_mc"], "m2_p_normal": sc.m2["p_normal"]})
        if progress and (s + 1) % 10 == 0:
            progress(f"calibration {s + 1}/{n_sims}")
    summary = {}
    keys = sorted({r["key"] for r in rows})
    for key in keys:
        rr = [r for r in rows if r["key"] == key]
        out = {}
        for metric in ("m1_p_mc", "m1_p_normal", "m2_p_mc", "m2_p_normal"):
            v = np.array([r[metric] for r in rr if r[metric] is not None])
            if v.size == 0:
                continue
            out[metric] = {"n": int(v.size), "rate_below_0.05": float((v < 0.05).mean()),
                           "ks_uniform_p": float(kstest(v, "uniform").pvalue), "mean": float(v.mean())}
        summary[key] = out
    allp = np.array([r[m] for r in rows for m in ("m1_p_mc", "m2_p_mc") if r[m] is not None])
    summary["_pooled"] = {"n": int(allp.size), "rate_below_0.05": float((allp < 0.05).mean()),
                          "rate_below_0.01": float((allp < 0.01).mean())}
    return {"n_sims": n_sims, "n_draws": n_draws, "t_start": t_start, "K": K, "B": B, "seed": seed,
            "summary": summary}


def calibrate_audit(game: GameSpec, n_draws: int, audit_null: np.ndarray, n_sims: int, seed: int) -> dict:
    """Audit battery on fresh fair histories, p-values from the stored null."""
    bat = Battery(game, n_draws)
    ps = np.empty((n_sims, len(TEST_IDS)))
    rng = rng_for(seed, "audit-calibration")
    for s in range(n_sims):
        obs = bat.stats(uniform_draws(rng, n_draws, game.n_numbers, game.k_drawn))
        ps[s] = [mc_pvalue(obs[j], audit_null[:, j]) for j in range(len(TEST_IDS))]
    holm_any = ps.min(axis=1) * len(TEST_IDS) < 0.05      # Holm rejects anything iff p_min < alpha/m
    return {"n_sims": n_sims,
            "per_test_rate_below_0.05": dict(zip(TEST_IDS, (ps < 0.05).mean(0).round(4).tolist())),
            "familywise_holm_rejection_rate": float(holm_any.mean())}


# ---- vectorised forecasters for power simulations ----------------------------------
def _cum_counts(draws: np.ndarray, N: int) -> np.ndarray:
    X = incidence(draws, N).astype(np.float64)
    return np.vstack([np.zeros((1, N)), np.cumsum(X, axis=0)])       # C[t] = counts before t


def fast_hot_all(C: np.ndarray, t_idx: np.ndarray, beta: float, k: int) -> np.ndarray:
    c = C[t_idx]
    sd = c.std(1, keepdims=True)
    z = np.where(sd > 0, (c - c.mean(1, keepdims=True)) / np.where(sd > 0, sd, 1), 0.0)
    w = np.exp(beta * z)
    return k * w / w.sum(1, keepdims=True)


def fast_bayes_all(C: np.ndarray, t_idx: np.ndarray, p: float, k: int) -> np.ndarray:
    x = C[t_idx]
    n = t_idx.astype(np.float64)[:, None]
    N = x.shape[1]
    s2 = ((x - n * p) ** 2).sum(1, keepdims=True)
    tau2 = np.maximum(0.0, (s2 - N * n * p * (1 - p)) / (N * n * n))
    has = tau2 > 0
    kappa = np.maximum(p * (1 - p) / np.where(has, tau2, 1.0) - 1.0, 1e-6)
    post = np.where(has, (kappa * p + x) / (kappa + n), p)
    return k * post / post.sum(1, keepdims=True)


def _lin(A: np.ndarray, X: np.ndarray, k: int) -> tuple[float, float, float]:
    """Observed linear score, its null mean, and z (0 when the null variance is 0)."""
    mean, var = _linear_null_moments(A, k)
    obs = float((A * X).sum())
    return obs, mean, ((obs - mean) / var ** 0.5 if var > 0 else 0.0)


def _analytic_tests(pi: np.ndarray, tickets_count: np.ndarray, actual_X: np.ndarray, p: float, k: int) -> tuple[float, float]:
    """One-sided normal p-values for M1 and M2 (p = 0.5 when a forecast is exactly uniform)."""
    a, _ = log_gain_terms(pi, p)
    _, _, z1 = _lin(a, actual_X, k)
    _, _, z2 = _lin(tickets_count, actual_X, k)
    return float(norm.sf(z1)), float(norm.sf(z2))


def _rule_stats(pi: np.ndarray, cnt: np.ndarray, X: np.ndarray, p: float, k: int) -> dict:
    """What the pre-registered decision rule looks at, for one period: z, gain, and half-period z."""
    a, b = log_gain_terms(pi, p)
    o1, _, z1 = _lin(a, X, k)
    o2, m2, z2 = _lin(cnt, X, k)
    T = X.shape[0]
    mid = T // 2
    hz1 = [_lin(a[sl], X[sl], k)[2] for sl in (slice(0, mid), slice(mid, T))]
    hz2 = [_lin(cnt[sl], X[sl], k)[2] for sl in (slice(0, mid), slice(mid, T))]
    return {"m1_z": z1, "m1_gain": o1 + float(b.sum()), "m1_half_z": hz1,
            "m2_z": z2, "m2_beats": o2 > m2, "m2_half_z": hz2}


def _rule_detects(hold: dict, dev: dict, metric: str, alpha_first: float) -> bool:
    """PREREG-v1 section 4.6 + deviation D2, for one method: the holdout p must clear Holm's first
    threshold alpha/m (a necessary condition for any Holm rejection), development z > 0, both holdout
    halves z > 0, and the method must beat uniform (M1 gain > 0; M2 above the fair expectation)."""
    z = hold[f"{metric}_z"]
    beats = hold["m1_gain"] > 0 if metric == "m1" else hold["m2_beats"]
    return bool(norm.sf(z) < alpha_first and dev[f"{metric}_z"] > 0 and min(hold[f"{metric}_half_z"]) > 0 and beats)


def oracle_inclusion(n_numbers: int, k: int, n_biased: int, delta: float, seed: int, n_draws: int = 400_000) -> tuple[float, float]:
    """True per-number inclusion probabilities (boosted, other) under the Plackett-Luce bias, by simulation."""
    w = np.ones(n_numbers)
    w[:n_biased] = 1.0 + delta
    inc = incidence(weighted_draws(rng_for(seed, "power-oracle-inclusion", delta), n_draws, w, k), n_numbers).mean(0)
    qb, qu = inc[:n_biased].mean(), inc[n_biased:].mean()
    scale = k / (n_biased * qb + (n_numbers - n_biased) * qu)
    return float(qb * scale), float(qu * scale)


def _counts_from_pi(pi: np.ndarray, K: int, rng: np.random.Generator) -> np.ndarray:
    """K tickets per row: top-6 conviction + (K-1) weighted samples; returns ticket counts per number."""
    T, N = pi.shape
    C = np.zeros((T, N))
    top = np.argsort(-pi, axis=1)[:, :6]
    C[np.arange(T)[:, None], top] += 1
    logw = np.log(np.clip(pi, 1e-300, None))
    for _ in range(K - 1):
        g = logw - np.log(rng.exponential(size=pi.shape))
        sel = np.argpartition(-g, 5, axis=1)[:, :6]
        C[np.arange(T)[:, None], sel] += 1
    return C


def pl_set_probability(weights: np.ndarray, subset: np.ndarray) -> float:
    """Exact probability that successive (Plackett-Luce) sampling draws exactly `subset`."""
    W = weights.sum()
    tot = 0.0
    for perm in permutations(subset.tolist()):
        pr, rem = 1.0, W
        for i in perm:
            pr *= weights[i] / rem
            rem -= weights[i]
        tot += pr
    return tot


def power_curve(game: GameSpec, n_draws: int, t_start: int, audit_null_a01: np.ndarray,
                deltas: list[float], n_biased: int, n_sims: int, K: int, seed: int,
                dev_start: int = 200, n_confirmatory: int = 22, alpha: float = 0.05) -> dict:
    """Detection power on planted-bias lotteries.

    'power' columns: a single test at alpha (optimistic). 'power_rule' columns: the actual
    pre-registered decision rule (Holm's first threshold alpha/n_confirmatory, development z > 0,
    both holdout halves z > 0, beats uniform). The history, the holdout tickets and every
    'power' column use the same random streams as the original PREREG-v1 run.
    """
    N, k, p = game.n_numbers, game.k_drawn, game.p_incl
    bat = Battery(game, n_draws)
    t_idx = np.arange(t_start, n_draws)
    t_dev = np.arange(dev_start, t_start)
    a1 = alpha / n_confirmatory
    out = []
    for delta in deltas:
        rej = {"audit_A01": 0, "hot_all_m1": 0, "hot_all_m2": 0, "bayes_m1": 0, "oracle_m1": 0, "oracle_m2": 0}
        rule = {"audit_A01": 0, "hot_all_m1": 0, "hot_all_m2": 0, "bayes_m1": 0, "oracle_m1": 0, "oracle_m2": 0}
        edge = {"hot_all_m2_per_ticket": [], "oracle_m2_per_ticket": []}
        qb, qu = oracle_inclusion(N, k, n_biased, delta, seed)
        for s in range(n_sims):
            rng = rng_for(seed, "power", delta, s)
            rng_dev = rng_for(seed, "power-dev-tickets", delta, s)
            w = np.ones(N)
            boosted = rng.choice(N, size=n_biased, replace=False)
            w[boosted] = 1.0 + delta
            draws = weighted_draws(rng, n_draws, w, k)
            obs = bat.stats(draws)
            pa = mc_pvalue(obs[0], audit_null_a01)
            rej["audit_A01"] += pa < alpha
            rule["audit_A01"] += pa < alpha / len(TEST_IDS)     # Holm's first threshold over the 19 audit tests
            C = _cum_counts(draws, N)
            X = incidence(draws[t_idx], N).astype(np.float64)
            Xd = incidence(draws[t_dev], N).astype(np.float64)
            pi_hot = fast_hot_all(C, t_idx, 0.1, k)
            cnt_hot = _counts_from_pi(pi_hot, K, rng)
            p1, p2 = _analytic_tests(pi_hot, cnt_hot, X, p, k)
            rej["hot_all_m1"] += p1 < alpha
            rej["hot_all_m2"] += p2 < alpha
            edge["hot_all_m2_per_ticket"].append((cnt_hot * X).sum() / (len(t_idx) * K))
            pi_hot_d = fast_hot_all(C, t_dev, 0.1, k)
            hh, hd = _rule_stats(pi_hot, cnt_hot, X, p, k), _rule_stats(pi_hot_d, _counts_from_pi(pi_hot_d, K, rng_dev), Xd, p, k)
            rule["hot_all_m1"] += _rule_detects(hh, hd, "m1", a1)
            rule["hot_all_m2"] += _rule_detects(hh, hd, "m2", a1)
            pi_b = fast_bayes_all(C, t_idx, p, k)
            pb, _ = _analytic_tests(pi_b, cnt_hot, X, p, k)
            rej["bayes_m1"] += pb < alpha
            bh, bd = _rule_stats(pi_b, cnt_hot, X, p, k), _rule_stats(fast_bayes_all(C, t_dev, p, k), np.zeros_like(Xd), Xd, p, k)
            rule["bayes_m1"] += _rule_detects(bh, bd, "m1", a1)
            pi_or = np.full((len(t_idx), N), qu)
            pi_or[:, boosted] = qb                  # the true inclusion probabilities (oracle ceiling)
            cnt_or = np.zeros_like(pi_or)
            cnt_or[:, boosted[:k]] = K            # all K tickets = the boosted numbers (upper bound)
            po1, po2 = _analytic_tests(pi_or, cnt_or, X, p, k)
            rej["oracle_m1"] += po1 < alpha
            rej["oracle_m2"] += po2 < alpha
            oh = _rule_stats(pi_or, cnt_or, X, p, k)
            od = _rule_stats(np.repeat(pi_or[:1], len(t_dev), axis=0), np.repeat(cnt_or[:1], len(t_dev), axis=0), Xd, p, k)
            rule["oracle_m1"] += _rule_detects(oh, od, "m1", a1)
            rule["oracle_m2"] += _rule_detects(oh, od, "m2", a1)
            edge["oracle_m2_per_ticket"].append((cnt_or * X).sum() / (len(t_idx) * K))
        wv = np.ones(N)
        wv[np.arange(n_biased)] = 1.0 + delta
        jp_ratio = pl_set_probability(wv, np.arange(k)) * comb(N, k) if n_biased >= k else None
        out.append({"delta": delta, "n_sims": n_sims,
                    "power": {kk: v / n_sims for kk, v in rej.items()},
                    "power_rule": {kk: v / n_sims for kk, v in rule.items()},
                    "mean_matches_per_ticket": {kk: float(np.mean(v)) for kk, v in edge.items()},
                    "oracle_inclusion": {"boosted": qb, "other": qu},
                    "jackpot_prob_ratio_if_boosted_set_known": jp_ratio})
    return {"n_draws": n_draws, "t_start": t_start, "dev_start": dev_start, "n_biased_numbers": n_biased, "K": K,
            "seed": seed, "alpha": alpha, "n_confirmatory": n_confirmatory,
            "fair_matches_per_ticket": game.expected_matches_per_ticket(), "results": out}

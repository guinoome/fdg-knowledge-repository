"""Workstreams B and D: description of the history, and the pre-registered battery
of tests of the fair-draw null hypothesis.

H0 (fair draw): each draw is an independent, uniformly random ordered sample of k
distinct numbers from 1..N.

Every statistic below gets a Monte Carlo p-value: the same statistic is computed on
B datasets simulated under H0 with the same number of draws. This needs no
asymptotic approximation and correctly handles sampling without replacement
(numbers within a draw are negatively correlated, so textbook chi-square degrees of
freedom are wrong for raw frequency counts).
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from math import comb

import numpy as np

from .game import GameSpec
from .nullsim import incidence, rng_for, uniform_draws, weighted_draws

TESTS: list[tuple[str, str, str]] = [
    ("A01", "freq_chi2", "Number frequencies vs k/N (chi-square form, all draws)"),
    ("A02", "block_homogeneity", "Frequency stability across 4 equal chronological blocks"),
    ("A03", "pair_dispersion", "Pair co-occurrence dispersion over all pairs"),
    ("A04", "pair_max", "Largest pair co-occurrence count"),
    ("A05", "triple_dispersion", "Triple co-occurrence dispersion over all triples"),
    ("A06", "triple_max", "Largest triple co-occurrence count"),
    ("A07", "sum_chi2", "Sum of the six numbers vs its exact distribution"),
    ("A08", "odd_chi2", "Odd/even split vs hypergeometric"),
    ("A09", "low_chi2", "Low (1-29) / high (30-58) split vs hypergeometric"),
    ("A10", "consecutive_chi2", "Adjacent-number pairs per draw vs exact distribution"),
    ("A11", "decade_chi2", "Decade-group totals (1-9, 10-19, ..., 50-58)"),
    ("A12", "last_digit_chi2", "Ending-digit totals"),
    ("A13", "lag1_overlap", "Numbers repeated from the previous draw (|z| of mean overlap)"),
    ("A14", "overlap_lags_1_10", "Repeat-overlap portmanteau, lags 1-10 (sum of z^2)"),
    ("A15", "gap_chi2", "Gaps between appearances vs geometric(k/N)"),
    ("A16", "runs_sumsq", "Per-number Wald-Wolfowitz runs test, sum of z^2"),
    ("A17", "cusum_max", "Change point: largest standardized CUSUM of any number"),
    ("A18", "position_chi2", "Published ball position x number uniformity"),
    ("A19", "near_repeat_pairs", "Pairs of draws sharing 5 or more numbers"),
]
TEST_IDS = [t[0] for t in TESTS]


def _merge_groups(probs: np.ndarray, n: int, min_exp: float) -> list[list[int]]:
    groups: list[list[int]] = []
    cur: list[int] = []
    mass = 0.0
    for i, p in enumerate(probs):
        cur.append(i)
        mass += p
        if mass * n >= min_exp:
            groups.append(cur)
            cur, mass = [], 0.0
    if cur:
        if groups:
            groups[-1].extend(cur)
        else:
            groups.append(cur)
    return groups


def _chi2_grouped(counts: np.ndarray, probs: np.ndarray, groups: list[list[int]], total: float) -> float:
    o = np.array([counts[g].sum() for g in groups], dtype=np.float64)
    e = np.array([probs[g].sum() for g in groups], dtype=np.float64) * total
    return float(((o - e) ** 2 / e).sum())


class Battery:
    """Pre-computes everything that depends only on (game, n) so that the statistic
    vector can be evaluated quickly on thousands of simulated datasets."""

    def __init__(self, game: GameSpec, n_draws: int):
        self.g = game
        self.n = n_draws
        N, k = game.n_numbers, game.k_drawn
        self.N, self.k, self.p = N, k, game.p_incl
        self.blocks = np.array_split(np.arange(n_draws), 4)
        self.iu = np.triu_indices(N, 1)
        self.pair_E = n_draws * game.pair_prob()
        self.triple_E = n_draws * game.triple_prob()
        self.n_triples = comb(N, 3)
        self.tri_pos = np.array(list(combinations(range(k), 3)))
        # sum distribution bins (expected >= 10 per bin)
        spmf = game.sum_pmf()
        sums = np.array(sorted(spmf))
        self.sum_min = int(sums[0])
        probs = np.array([spmf[s] for s in sums])
        self.sum_probs = probs
        self.sum_groups = _merge_groups(probs, n_draws, 10.0)
        self.half = N // 2  # 29 for N=58
        self.odd_probs = np.array(game.group_count_pmf((N + 1) // 2))
        self.odd_groups = _merge_groups(self.odd_probs, n_draws, 5.0)
        self.low_probs = np.array(game.group_count_pmf(self.half))
        self.low_groups = _merge_groups(self.low_probs, n_draws, 5.0)
        self.cons_probs = np.array(game.consecutive_pmf())
        self.cons_groups = _merge_groups(self.cons_probs, n_draws, 5.0)
        nums = np.arange(1, N + 1)
        self.decade_of = nums // 10
        self.decade_sizes = np.bincount(self.decade_of)
        self.digit_of = nums % 10
        self.digit_sizes = np.bincount(self.digit_of, minlength=10)
        self.max_lag = 10
        self.overlap_mu = k * k / N
        self.overlap_var = game.var_matches_per_ticket()
        # gap bins: 1..20 singly, 21-30, 31-45, 46+
        edges = list(range(1, 22)) + [31, 46]
        self.gap_edges = np.array(edges)            # left edges
        p = self.p
        q = lambda m: (1 - p) ** (m - 1)            # P(gap >= m)
        bins = []
        for i, lo in enumerate(edges):
            hi = edges[i + 1] if i + 1 < len(edges) else None
            bins.append(q(lo) - (q(hi) if hi else 0.0))
        self.gap_probs = np.array(bins)

    def stats(self, draws: np.ndarray) -> np.ndarray:
        N, k, p, n = self.N, self.k, self.p, draws.shape[0]
        assert n == self.n, "Battery built for a different number of draws"
        X = incidence(draws, N).astype(np.float32)
        c = X.sum(0, dtype=np.float64)
        out = np.empty(len(TESTS))
        E = n * p
        out[0] = ((c - E) ** 2 / E).sum()
        cb = np.stack([X[b].sum(0, dtype=np.float64) for b in self.blocks])
        nb = np.array([len(b) for b in self.blocks], dtype=np.float64)[:, None]
        eb = nb * c[None, :] / n
        mask = eb > 0
        out[1] = (((cb - eb) ** 2)[mask] / eb[mask]).sum()
        P = (X.T @ X).astype(np.float64)
        O = P[self.iu]
        out[2] = ((O - self.pair_E) ** 2 / self.pair_E).sum()
        out[3] = O.max()
        s = np.sort(draws.astype(np.int64) - 1, axis=1)
        tri = s[:, self.tri_pos]
        codes = (tri[..., 0] * N + tri[..., 1]) * N + tri[..., 2]
        tc = np.bincount(codes.reshape(-1), minlength=N ** 3).astype(np.float64)
        sum_o = float(tri.shape[0] * tri.shape[1])
        Et = self.triple_E
        out[4] = ((tc ** 2).sum() - 2 * Et * sum_o + self.n_triples * Et * Et) / Et
        out[5] = tc.max()
        sums = (s + 1).sum(1)
        sc = np.bincount(sums - self.sum_min, minlength=len(self.sum_probs))[: len(self.sum_probs)]
        out[6] = _chi2_grouped(sc, self.sum_probs, self.sum_groups, n)
        odd = ((s + 1) % 2 == 1).sum(1)
        out[7] = _chi2_grouped(np.bincount(odd, minlength=k + 1), self.odd_probs, self.odd_groups, n)
        low = ((s + 1) <= self.half).sum(1)
        out[8] = _chi2_grouped(np.bincount(low, minlength=k + 1), self.low_probs, self.low_groups, n)
        adj = (np.diff(s, axis=1) == 1).sum(1)
        out[9] = _chi2_grouped(np.bincount(adj, minlength=k), self.cons_probs, self.cons_groups, n)
        dec = np.bincount(self.decade_of, weights=c)
        de = n * k * self.decade_sizes / N
        out[10] = ((dec - de) ** 2 / de).sum()
        dig = np.bincount(self.digit_of, weights=c, minlength=10)
        ge = n * k * self.digit_sizes / N
        out[11] = ((dig - ge) ** 2 / ge).sum()
        zs = []
        for L in range(1, self.max_lag + 1):
            ov = (X[L:] * X[:-L]).sum(1, dtype=np.float64)
            zs.append((ov.mean() - self.overlap_mu) / np.sqrt(self.overlap_var / ov.size))
        zs = np.array(zs)
        out[12] = abs(zs[0])
        out[13] = (zs ** 2).sum()
        r, t = np.nonzero(X.T)
        gaps = np.diff(t)[r[1:] == r[:-1]]
        gidx = np.searchsorted(self.gap_edges, gaps, side="right") - 1
        gcount = np.bincount(gidx, minlength=len(self.gap_probs)).astype(np.float64)
        ge2 = self.gap_probs * gaps.size
        out[14] = ((gcount - ge2) ** 2 / ge2).sum()
        n1 = c
        n0 = n - c
        R = 1 + (X[1:] != X[:-1]).sum(0, dtype=np.float64)
        mu = 2 * n0 * n1 / n + 1
        var = 2 * n0 * n1 * (2 * n0 * n1 - n) / (n * n * (n - 1))
        z = np.where(var > 0, (R - mu) / np.sqrt(np.where(var > 0, var, 1)), 0.0)
        out[15] = (z ** 2).sum()
        S = np.cumsum(X - p, axis=0, dtype=np.float64) / np.sqrt(n * p * (1 - p))
        out[16] = np.abs(S).max()
        pos = np.stack([np.bincount(draws[:, j].astype(np.int64) - 1, minlength=N) for j in range(k)]).astype(np.float64)
        pe = n / N
        out[17] = ((pos - pe) ** 2 / pe).sum()
        M = X @ X.T
        out[18] = float((np.triu(M, 1) >= 5).sum())
        return out


@dataclass
class AuditResult:
    observed: np.ndarray      # (T,)
    null: np.ndarray          # (B, T)
    p_mc: np.ndarray
    p_holm: np.ndarray
    q_bh: np.ndarray
    n_sims: int
    seed: int


def holm(p: np.ndarray) -> np.ndarray:
    p = np.asarray(p, dtype=np.float64)
    m = p.size
    order = np.argsort(p)
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p[i]))
        adj[i] = running
    return adj


def benjamini_hochberg(p: np.ndarray) -> np.ndarray:
    p = np.asarray(p, dtype=np.float64)
    m = p.size
    order = np.argsort(p)[::-1]
    q = np.empty(m)
    running = 1.0
    for rank_from_top, i in enumerate(order):
        rank = m - rank_from_top
        running = min(running, p[i] * m / rank)
        q[i] = running
    return q


def mc_pvalue(observed: float, null: np.ndarray) -> float:
    """Upper-tail Monte Carlo p-value with the +1 correction (never exactly 0)."""
    return (1.0 + float((null >= observed - 1e-12).sum())) / (null.size + 1.0)


def null_distribution(game: GameSpec, n_draws: int, n_sims: int, seed: int) -> np.ndarray:
    bat = Battery(game, n_draws)
    rng = rng_for(seed, "audit-null", n_draws)
    out = np.empty((n_sims, len(TESTS)))
    for b in range(n_sims):
        out[b] = bat.stats(uniform_draws(rng, n_draws, game.n_numbers, game.k_drawn))
    return out


def run_audit(draws: np.ndarray, game: GameSpec, n_sims: int, seed: int,
              null: np.ndarray | None = None) -> AuditResult:
    bat = Battery(game, draws.shape[0])
    obs = bat.stats(draws)
    if null is None:
        null = null_distribution(game, draws.shape[0], n_sims, seed)
    p = np.array([mc_pvalue(obs[j], null[:, j]) for j in range(len(TESTS))])
    return AuditResult(obs, null, p, holm(p), benjamini_hochberg(p), null.shape[0], seed)


def heterogeneity_bound(audit: AuditResult, game: GameSpec, n_draws: int) -> dict:
    """Method-of-moments estimate and one-sided 95% upper bound for tau, the spread
    (SD across numbers) of true per-number inclusion probabilities.

    Under heterogeneity, E[A01] ~= N(1-p) + n*N*tau^2/p. Noise >= its null 5th
    percentile with 95% probability, so signal <= A01 - q05(null)."""
    N, p = game.n_numbers, game.p_incl
    a01 = audit.observed[0]
    null_mean = audit.null[:, 0].mean()
    q05 = np.quantile(audit.null[:, 0], 0.05)
    tau2_hat = max(0.0, (a01 - null_mean) * p / (n_draws * N))
    tau2_up = max(0.0, (a01 - q05) * p / (n_draws * N))
    return {"tau_hat": tau2_hat ** 0.5, "tau_upper95": tau2_up ** 0.5,
            "relative_tau_hat": tau2_hat ** 0.5 / p, "relative_tau_upper95": tau2_up ** 0.5 / p,
            "p_incl": p}


def mc_pvalue_lower(observed: float, null: np.ndarray) -> float:
    """Lower-tail Monte Carlo p-value: is the statistic unusually SMALL (draws 'too regular')?"""
    return (1.0 + float((null <= observed + 1e-12).sum())) / (null.size + 1.0)


def bridge_cusum(draws: np.ndarray, n_numbers: int) -> float:
    """Exploratory change-point statistic (outside the pre-registered family): for each number,
    the largest |S_t - (t/n) S_n| / sqrt(n p (1-p)), i.e. drift measured against that number's own
    overall rate (a Brownian-bridge CUSUM), maximised over numbers. Unlike A17 it does not re-test
    the overall frequency."""
    X = incidence(draws, n_numbers).astype(np.float64)
    n = X.shape[0]
    S = np.cumsum(X, axis=0)
    t = np.arange(1, n + 1)[:, None] / n
    p = draws.shape[1] / n_numbers
    return float(np.abs(S - t * S[-1]).max() / np.sqrt(n * p * (1 - p)))


def bridge_cusum_null(game: GameSpec, n_draws: int, n_sims: int, seed: int) -> np.ndarray:
    rng = rng_for(seed, "audit-bridge-cusum")
    return np.array([bridge_cusum(uniform_draws(rng, n_draws, game.n_numbers, game.k_drawn), game.n_numbers)
                     for _ in range(n_sims)])


def heterogeneity_upper_sim(a01_observed: float, game: GameSpec, n_draws: int, seed: int,
                            sims: int = 2000, grid: tuple[float, ...] | None = None, level: float = 0.05) -> dict:
    """Simulation-based one-sided upper bound for the spread of true per-number inclusion probabilities.

    For a grid of log-weight scales s, simulate lotteries whose 58 balls have weights exp(s * z)
    (z: fresh standardised normal scores each simulation; Plackett-Luce draws), compute A01, and find
    the smallest spread at which P(A01 <= observed) <= level. Spread is reported relative to 6/58,
    via the PL compression factor c (relative inclusion spread = c * s for small s), estimated once
    by a large simulation. Replaces the method-of-moments shift bound, which collapses towards zero
    when the observed A01 is below its null mean (red-team finding 5; deviation D2)."""
    N, k, p = game.n_numbers, game.k_drawn, game.p_incl
    grid = grid or tuple(round(0.002 * i, 3) for i in range(0, 16))
    # compression factor of PL sampling: d(inclusion/p)/d(log weight) near equal weights
    rng_c = rng_for(seed, "tau-bound-compression")
    zc = rng_c.standard_normal(N)
    zc = (zc - zc.mean()) / zc.std()
    wc = np.exp(0.05 * zc)
    inc = np.zeros(N)
    for _ in range(10):                                   # 2M draws in memory-bounded chunks
        inc += np.bincount(weighted_draws(rng_c, 200_000, wc, k).reshape(-1).astype(np.int64) - 1, minlength=N)
    inc /= 2_000_000
    c = float(np.polyfit(zc, inc / p - 1.0, 1)[0] / 0.05)
    rows = []
    for sc in grid:
        rng = rng_for(seed, "tau-bound", sc)
        le = 0
        for _ in range(sims):
            z = rng.standard_normal(N)
            z = (z - z.mean()) / z.std()
            d = weighted_draws(rng, n_draws, np.exp(sc * z), k)
            cnt = np.bincount(d.reshape(-1).astype(np.int64) - 1, minlength=N)
            le += ((cnt - n_draws * p) ** 2 / (n_draws * p)).sum() <= a01_observed + 1e-12
        rows.append({"log_weight_scale": sc, "relative_spread": c * sc, "p_a01_le_observed": le / sims})
    upper = None
    for r0, r1 in zip(rows, rows[1:]):
        if r0["p_a01_le_observed"] > level >= r1["p_a01_le_observed"]:
            f = (r0["p_a01_le_observed"] - level) / (r0["p_a01_le_observed"] - r1["p_a01_le_observed"])
            upper = r0["relative_spread"] + f * (r1["relative_spread"] - r0["relative_spread"])
            break
    if upper is None and rows[0]["p_a01_le_observed"] <= level:
        upper = 0.0
    return {"method": "simulation inversion of A01", "level": level, "sims_per_point": sims,
            "pl_compression_factor": c, "grid": rows, "relative_spread_upper": upper,
            "absolute_spread_upper": None if upper is None else upper * p}


def describe(draws: np.ndarray, game: GameSpec, windows=(10, 20, 50, 100, 200)) -> dict:
    """Workstream B description. Descriptive only: none of this is a prediction."""
    N, k, p = game.n_numbers, game.k_drawn, game.p_incl
    n = draws.shape[0]
    X = incidence(draws, N).astype(np.int64)
    c = X.sum(0)
    E = n * p
    sd = np.sqrt(n * p * (1 - p))
    freq = [{"number": i + 1, "count": int(c[i]), "expected": E, "z": float((c[i] - E) / sd)} for i in range(N)]
    win = {}
    for w in windows:
        cw = X[-w:].sum(0)
        win[str(w)] = {"counts": cw.tolist(), "expected": w * p,
                       "top": [int(i + 1) for i in np.argsort(-cw, kind="stable")[:6]],
                       "bottom": [int(i + 1) for i in np.argsort(cw, kind="stable")[:6]]}
    last_seen = np.full(N, -1)
    for t in range(n):
        last_seen[X[t] == 1] = t
    current_gap = np.where(last_seen >= 0, n - 1 - last_seen, n)
    P = X.T @ X
    iu = np.triu_indices(N, 1)
    pe = n * game.pair_prob()
    order = np.argsort(-P[iu], kind="stable")[:10]
    top_pairs = [{"pair": [int(iu[0][j] + 1), int(iu[1][j] + 1)], "count": int(P[iu][j]), "expected": pe} for j in order]
    s = np.sort(draws, axis=1).astype(np.int64)
    tri_counts: dict[tuple, int] = {}
    for row in s:
        for t3 in combinations(row.tolist(), 3):
            tri_counts[t3] = tri_counts.get(t3, 0) + 1
    top_tri = sorted(tri_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
    sums = s.sum(1)
    odd = (s % 2 == 1).sum(1)
    low = (s <= N // 2).sum(1)
    adj = (np.diff(s, axis=1) == 1).sum(1)
    ov1 = (X[1:] * X[:-1]).sum(1)
    sum_mean0 = k * (N + 1) / 2
    sum_var0 = k * (N * N - 1) / 12 * (N - k) / (N - 1)
    return {
        "n_draws": n,
        "frequency": freq,
        "frequency_most": [f["number"] for f in sorted(freq, key=lambda f: (-f["count"], f["number"]))[:10]],
        "frequency_least": [f["number"] for f in sorted(freq, key=lambda f: (f["count"], f["number"]))[:10]],
        "windows": win,
        "current_gap": current_gap.tolist(),
        "longest_current_gaps": [int(i + 1) for i in np.argsort(-current_gap, kind="stable")[:6]],
        "top_pairs": top_pairs,
        "pair_expected": pe,
        "top_triples": [{"triple": list(t3), "count": cnt} for t3, cnt in top_tri],
        "triple_expected": n * game.triple_prob(),
        "sum": {"mean": float(sums.mean()), "sd": float(sums.std(ddof=1)), "min": int(sums.min()), "max": int(sums.max()),
                "null_mean": sum_mean0, "null_sd": sum_var0 ** 0.5},
        "odd_dist": np.bincount(odd, minlength=k + 1).tolist(),
        "odd_expected": (np.array(game.group_count_pmf((N + 1) // 2)) * n).tolist(),
        "low_dist": np.bincount(low, minlength=k + 1).tolist(),
        "low_expected": (np.array(game.group_count_pmf(N // 2)) * n).tolist(),
        "adjacent_dist": np.bincount(adj, minlength=k).tolist(),
        "adjacent_expected": (np.array(game.consecutive_pmf()) * n).tolist(),
        "lag1_overlap_mean": float(ov1.mean()),
        "lag1_overlap_null_mean": k * k / N,
        "lag1_overlap_dist": np.bincount(ov1, minlength=k + 1).tolist(),
        "lag1_overlap_expected": (np.array(game.match_pmf()) * (n - 1)).tolist(),
    }

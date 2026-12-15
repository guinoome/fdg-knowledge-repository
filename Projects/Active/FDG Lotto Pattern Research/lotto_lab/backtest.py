"""Walk-forward backtesting and the tests that decide "better than random?".

Protocol per target draw t: the method sees only draws before t, outputs its
forecast and K tickets; all predictions for a period are generated and hashed
before any of them is scored. Scoring is a separate pass.

The null: if draws are fair, each target draw is a uniformly random k-subset
independent of everything before it. Holding the method's predictions fixed and
redrawing the targets at random gives the distribution of its score under "no
edge". This is valid for methods whose forecast at t depends only on draws before
t through a fixed rule (all registered methods). It is NOT automatically valid for
a method that changes behaviour in reaction to its own running score (for example
"switch to uniform once ahead"): such a method makes the score's conditional
variance path-dependent and can inflate the false-positive rate. Calibration on
simulated fair lotteries checks the size empirically.

Metrics (pre-registered):
  M1  total log-score gain vs the uniform forecast, in nats (marginal forecasters).
      Proper scoring rule: under H0 its expectation is -sum KL(p || pi) <= 0 for
      every forecast. Its z / p-value measure whether the forecast tracks the draws
      better than chance would allow (a test of H0); whether it actually BEATS the
      uniform forecast is the sign of the gain itself, checked separately.
  M2  total main-number matches over K tickets per draw (all methods).
  Secondary: tickets with >=3, >=4, >=5, 6 matches; conviction-ticket matches.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

import numpy as np
from scipy.stats import norm

from .game import GameSpec
from .nullsim import random_subset_indices, rng_for
from .strategies import Strategy, make_context


@dataclass
class PredictionSet:
    key: str
    family: str
    variant: str
    kind: str
    params: dict
    t_index: np.ndarray            # (T,) target indices into the dataset
    pi: np.ndarray | None          # (T, N) inclusion probabilities, or None
    tickets: np.ndarray            # (T, K, k) 1-based sorted
    sha256: str = ""

    def digest(self) -> str:
        h = hashlib.sha256()
        h.update(self.key.encode())
        h.update(self.t_index.astype(np.int64).tobytes())
        if self.pi is not None:
            h.update(np.round(self.pi, 12).astype(np.float64).tobytes())
        h.update(self.tickets.astype(np.int16).tobytes())
        return h.hexdigest()


def validate_tickets(tk: np.ndarray, game: GameSpec) -> None:
    N, k = game.n_numbers, game.k_drawn
    if tk.ndim != 2 or tk.shape[1] != k:
        raise ValueError(f"tickets must be (K, {k}), got {tk.shape}")
    if tk.min() < 1 or tk.max() > N:
        raise ValueError("ticket number outside range")
    if any(len(set(row.tolist())) != k for row in tk):
        raise ValueError("ticket with duplicate numbers")


def generate(draws: np.ndarray, t_indices: np.ndarray, strategy: Strategy, game: GameSpec,
             K: int, seed: int, labels: list[str] | None = None) -> PredictionSet:
    strategy.reset()
    T, N, k = len(t_indices), game.n_numbers, game.k_drawn
    pis = np.empty((T, N)) if strategy.kind == "marginal" else None
    tks = np.empty((T, K, k), dtype=np.int16)
    for j, t in enumerate(t_indices):
        lab = labels[t] if labels else str(int(t))
        ctx = make_context(draws, int(t), game, rng_for(seed, strategy.key, lab), lab)
        pi = None
        if strategy.kind == "marginal":
            pi = strategy.predict(ctx)
            if pi.shape != (N,) or not np.isfinite(pi).all() or abs(pi.sum() - k) > 1e-6:
                raise ValueError(f"{strategy.key}: invalid forecast at t={t}")
            pis[j] = pi
        tk = np.sort(np.asarray(strategy.tickets(ctx, K, pi=pi)), axis=1)
        validate_tickets(tk, game)
        tks[j] = tk
    ps = PredictionSet(strategy.key, strategy.family, strategy.variant, strategy.kind,
                       strategy.params(), np.asarray(t_indices), pis, tks)
    ps.sha256 = ps.digest()
    return ps


# ---- scoring ------------------------------------------------------------------------
def _linear_null_moments(A: np.ndarray, k: int) -> tuple[float, float]:
    """Mean and variance of sum_t sum_{i in D_t} A[t, i] for uniform random k-subsets D_t."""
    N = A.shape[1]
    mean = (k / N) * A.sum()
    var_pop = A.var(axis=1)                          # population variance per row
    var = (k * (N - k) / (N - 1) * var_pop).sum()
    return float(mean), float(var)


def _gather_sum(A: np.ndarray, null_idx: np.ndarray, chunk: int = 500) -> np.ndarray:
    B, T, k = null_idx.shape
    rows = np.arange(T)[None, :, None]
    out = np.empty(B)
    for s in range(0, B, chunk):
        out[s:s + chunk] = A[rows, null_idx[s:s + chunk].astype(np.int64)].sum(axis=(1, 2))
    return out


def log_gain_terms(pi: np.ndarray, p: float) -> tuple[np.ndarray, np.ndarray]:
    """Per-draw log-score gain = b_t + sum_{i in D_t} a_ti (Bernoulli log score per number)."""
    pi = np.clip(pi, 1e-12, 1 - 1e-12)
    a = np.log(pi / p) - np.log((1 - pi) / (1 - p))
    b = np.log((1 - pi) / (1 - p)).sum(axis=1)
    return a, b


@dataclass
class Score:
    key: str
    family: str
    variant: str
    kind: str
    n_draws: int
    n_tickets: int
    m1: dict | None
    m2: dict
    tiers: dict
    conviction: dict
    halves: dict
    sha256: str
    extra: dict = field(default_factory=dict)


def score(ps: PredictionSet, draws: np.ndarray, game: GameSpec, null_idx: np.ndarray | None,
          tier_mc: bool = False) -> Score:
    """Score a frozen PredictionSet against the actual draws.

    null_idx: (B, T, k) zero-based random draws for the Monte Carlo null, shared
    across methods (common random numbers). If None, only analytic moments are used.
    """
    if ps.digest() != ps.sha256:
        raise RuntimeError(f"{ps.key}: predictions changed after they were frozen")
    N, k, p = game.n_numbers, game.k_drawn, game.p_incl
    T, K = ps.tickets.shape[0], ps.tickets.shape[1]
    actual = draws[ps.t_index].astype(np.int64) - 1                       # (T, k)
    X = np.zeros((T, N))
    X[np.arange(T)[:, None], actual] = 1.0

    def linear_test(A: np.ndarray, const: float) -> dict:
        obs = float((A * X).sum() + const)
        mean, var = _linear_null_moments(A, k)
        mean += const
        sd = var ** 0.5
        z = (obs - mean) / sd if sd > 0 else 0.0
        res = {"observed": obs, "null_mean": mean, "null_sd": sd, "z": z,
               "p_normal": float(norm.sf(z)) if sd > 0 else 1.0}
        if null_idx is not None and sd > 0:
            nul = _gather_sum(A, null_idx) + const
            res["p_mc"] = (1.0 + float((nul >= obs - 1e-9).sum())) / (nul.size + 1.0)
            res["n_mc"] = int(nul.size)
        elif sd == 0:
            res["p_mc"] = 1.0
        return res

    m1 = None
    if ps.pi is not None:
        a, b = log_gain_terms(ps.pi, p)
        m1 = linear_test(a, float(b.sum()))
        m1["mean_gain_per_draw"] = m1["observed"] / T
    C = np.zeros((T, N))
    for j in range(K):
        C[np.arange(T)[:, None], ps.tickets[:, j].astype(np.int64) - 1] += 1     # numbers in a ticket are distinct
    m2 = linear_test(C, 0.0)
    m2["expected_per_ticket"] = game.expected_matches_per_ticket()
    m2["observed_per_ticket"] = m2["observed"] / (T * K)

    M = np.zeros((T, K, N), dtype=bool)
    M[np.arange(T)[:, None, None], np.arange(K)[None, :, None], ps.tickets.astype(np.int64) - 1] = True
    matches = M[np.arange(T)[:, None, None], np.arange(K)[None, :, None], actual[:, None, :]].sum(-1)   # (T, K)
    dist = np.bincount(matches.reshape(-1), minlength=k + 1)
    pmf = np.array(game.match_pmf())
    tiers = {"distribution": dist.tolist(), "expected": (pmf * T * K).tolist()}
    for m in (3, 4, 5, 6):
        tiers[f"ge{m}"] = int(dist[m:].sum())
        tiers[f"ge{m}_expected"] = float(pmf[m:].sum() * T * K)
    if tier_mc and null_idx is not None:
        B = null_idx.shape[0]
        ge3 = np.zeros(B)
        for t in range(T):
            mt = M[t][:, null_idx[:, t, :].astype(np.int64)].sum(-1)          # (K, B)
            ge3 += (mt >= 3).sum(0)
        tiers["ge3_p_mc"] = (1.0 + float((ge3 >= tiers["ge3"]).sum())) / (B + 1.0)

    conv = matches[:, 0]
    mu, var = game.expected_matches_per_ticket(), game.var_matches_per_ticket()
    conviction = {"observed": int(conv.sum()), "expected": mu * T,
                  "z": float((conv.sum() - mu * T) / np.sqrt(var * T))}
    conviction["p_normal"] = float(norm.sf(conviction["z"]))

    halves = {}
    mid = T // 2
    for name, sl in (("first", slice(0, mid)), ("second", slice(mid, T))):
        Xh = X[sl]
        h = {}
        if ps.pi is not None:
            a, b = log_gain_terms(ps.pi[sl], p)
            mean, var = _linear_null_moments(a, k)
            obs = float((a * Xh).sum() + b.sum())
            h["m1_z"] = (obs - mean - b.sum()) / var ** 0.5 if var > 0 else 0.0
            h["m1_gain"] = obs
        Ch = C[sl]
        mean, var = _linear_null_moments(Ch, k)
        h["m2_z"] = ((Ch * Xh).sum() - mean) / var ** 0.5 if var > 0 else 0.0
        halves[name] = h
    return Score(ps.key, ps.family, ps.variant, ps.kind, T, T * K, m1, m2, tiers, conviction, halves, ps.sha256)


def null_indices(game: GameSpec, T: int, B: int, seed: int, label: str) -> np.ndarray:
    return random_subset_indices(rng_for(seed, "backtest-null", label, T, B), (B, T), game.n_numbers, game.k_drawn)


def run_period(draws: np.ndarray, t_indices: np.ndarray, strategies: list[Strategy], game: GameSpec,
               K: int, seed: int, B: int, label: str, labels: list[str] | None = None,
               tier_mc: bool = False, progress=None, on_frozen=None) -> tuple[list[PredictionSet], list[Score]]:
    """Generate every prediction set, call on_frozen(preds) (e.g. to write digests and
    predictions to disk), and only then score."""
    nidx = null_indices(game, len(t_indices), B, seed, label) if B > 0 else None
    preds, scores = [], []
    for s in strategies:
        ps = generate(draws, t_indices, s, game, K, seed, labels)
        preds.append(ps)
        if progress:
            progress(f"generated {s.key}")
    # every prediction set is frozen (hashed) before any scoring happens
    if on_frozen is not None:
        on_frozen(preds)
    for ps in preds:
        scores.append(score(ps, draws, game, nidx, tier_mc=tier_mc))
    return preds, scores

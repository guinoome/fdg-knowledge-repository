"""Workstream E: candidate-generation methods, all with fixed, pre-registered variants.

Two kinds of method:
- marginal forecasters output pi, a probability for each number to be drawn
  (sum k). They are scored by a proper scoring rule (log score) and their tickets
  by matches. Tickets: #1 = the six highest-pi numbers ("conviction ticket"),
  #2..K = random samples weighted by pi.
- ticket constructors output tickets directly (pair/triple scoring, balanced
  constraints, coverage wheel). They are scored by matches only.

A method only ever sees Context.past: a read-only *copy* of the draws strictly
before the target draw. No reference to the full history is reachable from it.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations

import numpy as np

from .game import GameSpec
from .nullsim import incidence


@dataclass
class Context:
    past: np.ndarray            # (t, k) draws before the target, 1-based, read-only copy
    game: GameSpec
    rng: np.random.Generator
    target_label: str = ""
    _X: np.ndarray | None = field(default=None, repr=False)

    @property
    def t(self) -> int:
        return self.past.shape[0]

    @property
    def X(self) -> np.ndarray:
        if self._X is None:
            x = incidence(self.past, self.game.n_numbers).astype(np.float64)
            x.setflags(write=False)
            self._X = x
        return self._X


def make_context(full: np.ndarray, t: int, game: GameSpec, rng: np.random.Generator, label: str = "") -> Context:
    past = np.array(full[:t], copy=True)
    past.setflags(write=False)
    return Context(past=past, game=game, rng=rng, target_label=label)


# ---------------------------------------------------------------------------------
def to_inclusion(w: np.ndarray, k: int, cap: float = 0.999) -> np.ndarray:
    """Scale positive weights to inclusion probabilities summing to k, each <= cap."""
    w = np.clip(np.asarray(w, dtype=np.float64), 1e-12, None)
    pi = np.zeros_like(w)
    free = np.ones(w.size, dtype=bool)
    remaining = float(k)
    for _ in range(w.size):
        pi[free] = remaining * w[free] / w[free].sum()
        over = free & (pi > cap)
        if not over.any():
            break
        pi[over] = cap
        free &= ~over
        remaining = k - cap * (~free).sum()
    return pi


def zscore(v: np.ndarray) -> np.ndarray:
    v = np.asarray(v, dtype=np.float64)
    sd = v.std()
    return np.zeros_like(v) if sd == 0 else (v - v.mean()) / sd


def gumbel_topk(rng: np.random.Generator, logw: np.ndarray, k: int) -> np.ndarray:
    """Weighted sample of k distinct items (successive sampling / Plackett-Luce)."""
    g = logw - np.log(rng.exponential(size=logw.size))
    return np.sort(np.argpartition(-g, k - 1)[:k])


def tickets_from_pi(pi: np.ndarray, K: int, k: int, rng: np.random.Generator) -> np.ndarray:
    jitter = rng.random(pi.size) * 1e-9
    first = np.sort(np.argsort(-(pi + jitter), kind="stable")[:k])
    out = [first]
    logw = np.log(np.clip(pi, 1e-300, None))
    seen = {tuple(first)}
    tries = 0
    while len(out) < K and tries < 100 * K:
        tries += 1
        t = gumbel_topk(rng, logw, k)
        if tuple(t) not in seen:
            seen.add(tuple(t))
            out.append(t)
    while len(out) < K:                     # pathological pi only
        out.append(gumbel_topk(rng, np.zeros(pi.size), k))
    return np.array(out, dtype=np.int16) + 1


class Strategy:
    family = "base"
    kind = "marginal"     # or "tickets"

    def __init__(self):
        self.variant = "default"

    @property
    def key(self) -> str:
        return f"{self.family}:{self.variant}"

    def params(self) -> dict:
        return {}

    def reset(self) -> None:
        pass

    def predict(self, ctx: Context) -> np.ndarray:
        raise NotImplementedError

    def tickets(self, ctx: Context, K: int, pi: np.ndarray | None = None) -> np.ndarray:
        if pi is None:
            pi = self.predict(ctx)
        return tickets_from_pi(pi, K, ctx.game.k_drawn, ctx.rng)


# ---- marginal forecasters ----------------------------------------------------------
class Uniform(Strategy):
    family = "uniform"

    def predict(self, ctx):
        return np.full(ctx.game.n_numbers, ctx.game.p_incl)


class HotCold(Strategy):
    """Frequency in the last `window` draws (None = all), z-scored across numbers.
    sign=+1 'hot' (frequent numbers continue), sign=-1 'cold' (rare numbers are due)."""

    def __init__(self, window: int | None, beta: float, sign: int):
        super().__init__()
        self.window, self.beta, self.sign = window, beta, sign
        self.family = "hot" if sign > 0 else "cold"
        self.variant = f"w={'all' if window is None else window},beta={beta}"

    def params(self):
        return {"window": self.window, "beta": self.beta, "sign": self.sign}

    def predict(self, ctx):
        X = ctx.X if self.window is None else ctx.X[-self.window:]
        z = zscore(X.sum(0))
        return to_inclusion(np.exp(self.sign * self.beta * z), ctx.game.k_drawn)


class Recency(Strategy):
    """Exponentially decayed frequency, half-life h draws."""
    family = "recency"

    def __init__(self, halflife: float, beta: float):
        super().__init__()
        self.h, self.beta = halflife, beta
        self.variant = f"halflife={halflife},beta={beta}"

    def params(self):
        return {"halflife": self.h, "beta": self.beta}

    def predict(self, ctx):
        t = ctx.t
        lam = 0.5 ** (1.0 / self.h)
        w = lam ** np.arange(t - 1, -1, -1, dtype=np.float64)
        z = zscore(w @ ctx.X)
        return to_inclusion(np.exp(self.beta * z), ctx.game.k_drawn)


def current_gaps(X: np.ndarray) -> np.ndarray:
    t, N = X.shape
    idx = np.arange(t)[:, None]
    last = np.where(X > 0, idx, -1).max(0)
    return np.where(last >= 0, t - 1 - last, t).astype(np.float64)


class Gap(Strategy):
    """sign=+1 'overdue' (long current gap favoured); sign=-1 'short gap' (recent repeats)."""

    def __init__(self, beta: float, sign: int):
        super().__init__()
        self.beta, self.sign = beta, sign
        self.family = "overdue" if sign > 0 else "short_gap"
        self.variant = f"beta={beta}"

    def params(self):
        return {"beta": self.beta, "sign": self.sign}

    def predict(self, ctx):
        z = zscore(current_gaps(ctx.X))
        return to_inclusion(np.exp(self.sign * self.beta * z), ctx.game.k_drawn)


class Markov(Strategy):
    """First-order transition model: P(j drawn | i in previous draw), smoothed by a
    pseudo-counts toward the base rate, averaged over the previous draw's numbers."""
    family = "markov"

    def __init__(self, a: float):
        super().__init__()
        self.a = a
        self.variant = f"a={a}"

    def params(self):
        return {"a": self.a}

    def predict(self, ctx):
        X, p, k = ctx.X, ctx.game.p_incl, ctx.game.k_drawn
        if ctx.t < 2:
            return np.full(ctx.game.n_numbers, p)
        T = X[:-1].T @ X[1:]                 # T[i, j] = times j followed i
        Ni = X[:-1].sum(0)
        prev = np.flatnonzero(X[-1])
        cond = (T[prev] + self.a * p) / (Ni[prev][:, None] + self.a)
        return to_inclusion(cond.mean(0), k)


class BayesShrink(Strategy):
    """Empirical-Bayes beta-binomial. Estimates from the data how much true
    per-number probabilities vary; shrinks observed frequencies toward k/N by that
    amount. If the data show no excess variation it returns exactly uniform."""
    family = "bayes"

    def __init__(self, window: int | None = None):
        super().__init__()
        self.window = window
        self.variant = f"w={'all' if window is None else window}"

    def params(self):
        return {"window": self.window}

    def predict(self, ctx):
        X = ctx.X if self.window is None else ctx.X[-self.window:]
        n, N, p, k = X.shape[0], ctx.game.n_numbers, ctx.game.p_incl, ctx.game.k_drawn
        x = X.sum(0)
        s2 = ((x - n * p) ** 2).sum()
        tau2 = max(0.0, (s2 - N * n * p * (1 - p)) / (N * n * n))
        if tau2 <= 0 or n == 0:
            return np.full(N, p)
        kappa = max(p * (1 - p) / tau2 - 1.0, 1e-6)
        return to_inclusion((kappa * p + x) / (kappa + n), k)


def _features(X: np.ndarray, p: float) -> np.ndarray:
    """Causal features for every target index s = 0..t (uses rows < s only).
    Returns (t+1, N, 6): z of counts in last 10/50/200 and all draws, log gap, last-draw flag."""
    t, N = X.shape
    C = np.vstack([np.zeros((1, N)), np.cumsum(X, axis=0)])
    s = np.arange(t + 1)[:, None]
    feats = []
    for w in (10, 50, 200, None):
        if w is None:
            cnt, ln = C, s.astype(np.float64)
        else:
            lo = np.maximum(0, np.arange(t + 1) - w)
            cnt = C - C[lo]
            ln = np.minimum(s, w).astype(np.float64)
        feats.append((cnt - ln * p) / np.sqrt(np.maximum(ln, 1.0) * p * (1 - p)))
    idx = np.arange(t)[:, None]
    lastpos = np.where(X > 0, idx, -1)
    lastpos = np.maximum.accumulate(lastpos, axis=0)
    last_before = np.vstack([np.full((1, N), -1), lastpos])          # last index < s
    gap = np.where(last_before >= 0, s - 1 - last_before, s)
    feats.append(np.log1p(gap) - np.log1p((1 - p) / p))
    prev = np.vstack([np.zeros((1, N)), X])
    feats.append(prev)
    return np.stack(feats, axis=-1)


def _fit_logistic(F: np.ndarray, y: np.ndarray, l2: float, iters: int = 25) -> np.ndarray:
    A = np.hstack([np.ones((F.shape[0], 1)), F])
    w = np.zeros(A.shape[1])
    base = y.mean()
    w[0] = np.log(base / (1 - base))
    R = np.eye(A.shape[1]) * l2
    R[0, 0] = 0.0
    for _ in range(iters):
        z = np.clip(A @ w, -30, 30)
        mu = 1 / (1 + np.exp(-z))
        g = A.T @ (mu - y) + R @ w
        H = (A * (mu * (1 - mu))[:, None]).T @ A + R
        step = np.linalg.solve(H, g)
        w -= step
        if np.abs(step).max() < 1e-8:
            break
    return w


class Logistic(Strategy):
    """L2-regularised logistic regression on causal features (recent and long-run
    frequency, current gap, previous-draw flag), refitted every `refit` draws on all
    earlier draws. The only machine-learning method here; kept deliberately simple
    because the hypothesis it tests (a learnable combination of history features)
    is the same as the simpler methods'."""
    family = "logistic"

    def __init__(self, refit: int = 100, l2: float = 1.0, min_start: int = 50):
        super().__init__()
        self.refit, self.l2, self.min_start = refit, l2, min_start
        self.variant = f"refit={refit},l2={l2}"
        self.reset()

    def params(self):
        return {"refit": self.refit, "l2": self.l2, "min_start": self.min_start}

    def reset(self):
        self._w = None
        self._fit_at = -10 ** 9

    def predict(self, ctx):
        p, k = ctx.game.p_incl, ctx.game.k_drawn
        if ctx.t <= self.min_start + 10:
            return np.full(ctx.game.n_numbers, p)
        F = _features(ctx.X, p)
        if self._w is None or ctx.t - self._fit_at >= self.refit or ctx.t < self._fit_at:
            Ftr = F[self.min_start:ctx.t].reshape(-1, F.shape[-1])
            ytr = ctx.X[self.min_start:ctx.t].reshape(-1)
            self._w = _fit_logistic(Ftr, ytr, self.l2)
            self._fit_at = ctx.t
        A = np.hstack([np.ones((F.shape[1], 1)), F[ctx.t]])
        q = 1 / (1 + np.exp(-np.clip(A @ self._w, -30, 30)))
        return to_inclusion(q, k)


class Ensemble(Strategy):
    """Fixed average of five member forecasts (composition pre-registered)."""
    family = "ensemble"

    def __init__(self):
        super().__init__()
        self.members = [HotCold(None, 0.1, +1), Recency(30, 0.1), Markov(50), BayesShrink(None), Logistic()]
        self.variant = "hot+recency+markov+bayes+logistic"

    def reset(self):
        for m in self.members:
            m.reset()

    def predict(self, ctx):
        pis = np.stack([m.predict(ctx) for m in self.members])
        return to_inclusion(pis.mean(0), ctx.game.k_drawn)


# ---- ticket constructors -----------------------------------------------------------
def _pair_z(X: np.ndarray, game: GameSpec) -> np.ndarray:
    n = X.shape[0]
    E = max(n * game.pair_prob(), 1e-9)
    Z = (X.T @ X - E) / np.sqrt(E)
    np.fill_diagonal(Z, -np.inf)
    return Z


def _grow(seed: list[int], Z: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
    cur = list(seed)
    while len(cur) < k:
        score = Z[cur].sum(0) + rng.random(Z.shape[0]) * 1e-9
        score[cur] = -np.inf
        cur.append(int(np.argmax(score)))
    return np.sort(np.array(cur))


class PairScoring(Strategy):
    """Tickets built from historically over-represented pairs: seed with the r-th
    strongest pair, then greedily add the number with the largest summed pair z."""
    family = "pair"
    kind = "tickets"

    def __init__(self, window: int | None):
        super().__init__()
        self.window = window
        self.variant = f"w={'all' if window is None else window}"

    def params(self):
        return {"window": self.window}

    def tickets(self, ctx, K, pi=None):
        X = ctx.X if self.window is None else ctx.X[-self.window:]
        k = ctx.game.k_drawn
        Z = _pair_z(X, ctx.game)
        iu = np.triu_indices(Z.shape[0], 1)
        vals = Z[iu] + ctx.rng.random(iu[0].size) * 1e-9
        order = np.argsort(-vals)
        out, seen = [], set()
        for j in order:
            t = _grow([int(iu[0][j]), int(iu[1][j])], Z, k, ctx.rng)
            if tuple(t) not in seen:
                seen.add(tuple(t))
                out.append(t)
            if len(out) == K:
                break
        return np.array(out, dtype=np.int16) + 1


class TripleScoring(Strategy):
    """Tickets seeded with the most frequent historical triples, grown by pair z."""
    family = "triple"
    kind = "tickets"

    def tickets(self, ctx, K, pi=None):
        k, N = ctx.game.k_drawn, ctx.game.n_numbers
        s = np.sort(ctx.past.astype(np.int64) - 1, axis=1)
        tri_pos = np.array(list(combinations(range(k), 3)))
        tri = s[:, tri_pos].reshape(-1, 3)
        codes = (tri[:, 0] * N + tri[:, 1]) * N + tri[:, 2]
        cnt = np.bincount(codes, minlength=N ** 3).astype(np.float64)
        cnt += ctx.rng.random(cnt.size) * 1e-6
        Z = _pair_z(ctx.X, ctx.game)
        out, seen = [], set()
        for code in np.argsort(-cnt)[: 50 * K]:
            a, rem = divmod(int(code), N * N)
            b, c = divmod(rem, N)
            if not (a < b < c):
                continue
            t = _grow([a, b, c], Z, k, ctx.rng)
            if tuple(t) not in seen:
                seen.add(tuple(t))
                out.append(t)
            if len(out) == K:
                break
        return np.array(out, dtype=np.int16) + 1


class Balanced(Strategy):
    """'Well-balanced' tickets: 3 odd, 3 low (1-29), sum 151-203 (central ~50%),
    no run of 3 consecutive numbers, at most 2 per decade group; otherwise random."""
    family = "balanced"
    kind = "tickets"

    def tickets(self, ctx, K, pi=None):
        N, k = ctx.game.n_numbers, ctx.game.k_drawn
        out, seen = [], set()
        while len(out) < K:
            t = np.sort(ctx.rng.choice(N, size=k, replace=False)) + 1
            if (t % 2 == 1).sum() != 3 or (t <= N // 2).sum() != 3:
                continue
            if not (151 <= t.sum() <= 203):
                continue
            d = np.diff(t)
            if np.any((d[:-1] == 1) & (d[1:] == 1)):
                continue
            if np.bincount(t // 10).max() > 2:
                continue
            if tuple(t) not in seen:
                seen.add(tuple(t))
                out.append(t)
        return np.array(out, dtype=np.int16)


class Coverage(Strategy):
    """Coverage wheel: tickets share as few numbers as possible (9 disjoint tickets
    cover 54 numbers). Changes the spread of outcomes, not the expected matches."""
    family = "coverage"
    kind = "tickets"

    def tickets(self, ctx, K, pi=None):
        N, k = ctx.game.n_numbers, ctx.game.k_drawn
        perm = ctx.rng.permutation(N)
        out = []
        pos = 0
        while len(out) < K:
            if pos + k <= N:
                t = perm[pos:pos + k]
                pos += k
            else:
                rest = perm[pos:]
                fill = ctx.rng.choice(np.setdiff1d(np.arange(N), rest), size=k - rest.size, replace=False)
                t = np.concatenate([rest, fill])
                perm = ctx.rng.permutation(N)
                pos = 0
            out.append(np.sort(t))
        return np.array(out, dtype=np.int16) + 1


# ---- registry -----------------------------------------------------------------------
def registry() -> dict[str, list[Strategy]]:
    """Every family and every variant, fixed before any evaluation (PREREGISTRATION_v1)."""
    windows = [10, 20, 50, 100, 200, None]
    return {
        "uniform": [Uniform()],
        "hot": [HotCold(w, b, +1) for w in windows for b in (0.1, 0.3)],
        "cold": [HotCold(w, b, -1) for w in windows for b in (0.1, 0.3)],
        "recency": [Recency(h, b) for h in (10, 30, 100) for b in (0.1, 0.3)],
        "overdue": [Gap(b, +1) for b in (0.1, 0.3)],
        "short_gap": [Gap(b, -1) for b in (0.1, 0.3)],
        "markov": [Markov(a) for a in (10, 50)],
        "bayes": [BayesShrink(None), BayesShrink(200)],
        "logistic": [Logistic()],
        "ensemble": [Ensemble()],
        "pair": [PairScoring(None), PairScoring(200)],
        "triple": [TripleScoring()],
        "balanced": [Balanced()],
        "coverage": [Coverage()],
    }

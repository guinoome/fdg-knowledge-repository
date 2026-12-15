import sys
import numpy as np
from itertools import combinations
sys.path.insert(0, sys.argv[1])
from lotto_lab import backtest as bt, audit as au
from lotto_lab.game import load_game, GameSpec
game = load_game(sys.argv[1] + "/config/ul658.json")
N, k = 58, 6
rng = np.random.default_rng(0)
# 1. _linear_null_moments vs brute-force exact enumeration on a small game (N=10,k=3) and MC on N=58
A = rng.normal(size=(4, 10))
vals = []
for c in combinations(range(10), 3):
    vals.append(c)
per_row = np.array([[A[t, list(c)].sum() for c in vals] for t in range(4)])  # (T, 120)
exact_mean = per_row.mean(1).sum(); exact_var = per_row.var(1).sum()
m, v = bt._linear_null_moments(A, 3)
print("exact enum mean/var", exact_mean, exact_var, "formula", m, v)
A = rng.exponential(size=(50, N))
U = np.argsort(rng.random((200000, 50, N)), axis=-1)[..., :k] if False else None
B = 40000
idx = np.argsort(rng.random((B, 50, N)).astype(np.float32), axis=-1)[..., :k]
S = A[np.arange(50)[None, :, None], idx].sum((1, 2))
m, v = bt._linear_null_moments(A, k)
print("MC mean/var", S.mean(), S.var(), "formula", m, v)
# 2. M1 expectation under H0 for an arbitrary forecast summing to 6: equals -sum KL(Bern(p)||Bern(pi))
p = k / N
pi = bt_pi = np.clip(rng.dirichlet(np.ones(N)) * 6, 0.01, 0.9); pi = pi / pi.sum() * 6
a, b = bt.log_gain_terms(pi[None, :], p)
exact = (p * a).sum() + b.sum()
kl = -(p * np.log(p / pi) + (1 - p) * np.log((1 - p) / (1 - pi))).sum()
print("E[M1] formula", exact, "-sum KL", kl)
# 3. Holm/BH vs independent implementation
def holm2(p):
    m = len(p); o = np.argsort(p); adj = np.empty(m); cur = 0
    for r, i in enumerate(o):
        cur = max(cur, (m - r) * p[i]); adj[i] = min(1, cur)
    return adj
def bh2(p):
    m = len(p); o = np.argsort(p); q = np.empty(m)
    s = p[o] * m / np.arange(1, m + 1); s = np.minimum.accumulate(s[::-1])[::-1]
    q[o] = np.minimum(s, 1); return q
worst = 0
for _ in range(2000):
    pp = rng.random(rng.integers(1, 30)) ** 3
    if rng.random() < 0.3: pp = np.round(pp, 2)          # ties
    worst = max(worst, np.abs(au.holm(pp) - holm2(pp)).max(), np.abs(au.benjamini_hochberg(pp) - bh2(pp)).max())
print("max |diff| holm/bh vs reference", worst)
# BH can exceed 1?
print("BH of [0.9,0.95] ->", au.benjamini_hochberg(np.array([0.9, 0.95])), " p=[1,1]*?", au.benjamini_hochberg(np.array([1.0])))
# 4. halves z equals a direct recomputation; detection of altered predictions
from lotto_lab.nullsim import uniform_draws
from lotto_lab.strategies import HotCold
hist = uniform_draws(np.random.default_rng(5), 400)
t = np.arange(200, 401 - 1)
ps = bt.generate(hist, t, HotCold(20, 0.3, +1), game, 10, seed=3)
sc = bt.score(ps, hist, game, None)
X = np.zeros((t.size, N)); X[np.arange(t.size)[:, None], hist[t] - 1] = 1
a, b = bt.log_gain_terms(ps.pi, p)
for name, sl in (("first", slice(0, t.size // 2)), ("second", slice(t.size // 2, None))):
    mm, vv = bt._linear_null_moments(a[sl], k)
    z = ((a[sl] * X[sl]).sum() - mm) / vv ** 0.5
    print("half", name, "m1_z recomputed", z, "harness", sc.halves[name]["m1_z"])
for what in ("pi", "tickets", "t_index"):
    ps2 = bt.generate(hist, t, HotCold(20, 0.3, +1), game, 10, seed=3)
    if what == "pi": ps2.pi[3, 4] += 1e-6
    if what == "tickets": ps2.tickets[3, 2, 0] = 58 if ps2.tickets[3, 2, 0] != 58 else 57
    if what == "t_index": ps2.t_index[0] += 1
    try:
        bt.score(ps2, hist, game, None); print("altered", what, "NOT detected")
    except RuntimeError: print("altered", what, "detected")
ps3 = bt.generate(hist, t, HotCold(20, 0.3, +1), game, 10, seed=3)
ps3.pi[3, 4] += 1e-13
try:
    bt.score(ps3, hist, game, None); print("altered pi by 1e-13 NOT detected (rounding to 12 dp)")
except RuntimeError: print("1e-13 detected")
# 5. MC p-value formula and ties for discrete M2
null = np.array([3, 5, 5, 7]); print("mc p obs=5:", au.mc_pvalue(5, null), "expected (1+3)/5 =", 4 / 5)

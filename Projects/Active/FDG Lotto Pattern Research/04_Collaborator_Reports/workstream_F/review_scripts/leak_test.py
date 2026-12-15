"""Stronger look-ahead test: for EVERY target c in a window, alter all draws >= c and
regenerate the whole sequence (state carried from the first target). Predictions for
every target <= c must be bit-identical. Also uses date labels like the real CLI and
K=10 like the real runs, and spans a Logistic refit boundary."""
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from lotto_lab import backtest as bt
from lotto_lab.game import load_game
from lotto_lab.nullsim import uniform_draws
from lotto_lab.strategies import registry, Strategy, tickets_from_pi
game = load_game(sys.argv[1] + "/config/ul658.json")
hist = uniform_draws(np.random.default_rng(42), 420)
labels = [f"d{i}" for i in range(420)]
t_idx = np.arange(290, 312)          # Logistic refits at 290 and (state) carries; crosses no 100 boundary...
t_idx2 = np.arange(195, 215)         # ...this one starts below 200 so refit at 295? (refit every 100 from first t)
fails = []
for fam in registry().values():
    for s in fam:
        for tt in (t_idx, ):
            base = bt.generate(hist, tt, s, game, 10, seed=7, labels=labels)
            for c in tt[1:]:
                alt = hist.copy()
                alt[c:] = uniform_draws(np.random.default_rng(int(c)), 420 - c)
                sub = tt[tt <= c]
                b = bt.generate(alt, sub, s, game, 10, seed=7, labels=labels)
                if not np.array_equal(base.tickets[: sub.size], b.tickets):
                    fails.append((s.key, int(c), "tickets"))
                if base.pi is not None and not np.array_equal(base.pi[: sub.size], b.pi):
                    fails.append((s.key, int(c), "pi"))
print("variants tested:", sum(len(f) for f in registry().values()), "failures:", fails[:10], len(fails))

# Logistic refit boundary inside the window: targets 250..360 with alteration at 355
from lotto_lab.strategies import Logistic, Ensemble
for s in (Logistic(), Ensemble()):
    tt = np.arange(250, 360)
    base = bt.generate(hist, tt, s, game, 10, seed=7, labels=labels)
    alt = hist.copy(); alt[355:] = uniform_draws(np.random.default_rng(1), 65)
    b = bt.generate(alt, tt[tt <= 355], s, game, 10, seed=7, labels=labels)
    print(s.key, "refit-boundary run identical:", np.array_equal(base.pi[:106], b.pi), np.array_equal(base.tickets[:106], b.tickets))

# A leaky strategy that the project's own test would MISS: honest on the first target after
# reset, peeks at the target from the second target on.
class LeakyAfterFirst(Strategy):
    family, kind = "leaky", "tickets"
    def __init__(self, full):
        super().__init__(); self.full = full; self.n = 0
    def reset(self): self.n = 0
    def tickets(self, ctx, K, pi=None):
        self.n += 1
        if self.n == 1:
            return tickets_from_pi(np.full(58, 6 / 58), K, 6, ctx.rng)
        return np.tile(np.sort(self.full[ctx.t]), (K, 1))
# replicate the project's test logic exactly
h2 = uniform_draws(np.random.default_rng(42), 320)
s = LeakyAfterFirst(h2)
a = bt.generate(h2, np.arange(250, 262), s, game, 3, seed=1)
altered = h2.copy(); altered[250:] = uniform_draws(np.random.default_rng(99), 70)
s.full = altered
b = bt.generate(altered, np.arange(250, 262)[:1], s, game, 3, seed=1)
print("project's leakage test would PASS a leaky strategy:", np.array_equal(a.tickets[0], b.tickets[0]))
s.full = h2
sc = bt.score(a, h2, game, bt.null_indices(game, 12, 2000, 1, "x"))
print("  ...yet that strategy scores", sc.m2["observed"], "matches vs", round(sc.m2["null_mean"], 1), "expected, p_mc", sc.m2["p_mc"])

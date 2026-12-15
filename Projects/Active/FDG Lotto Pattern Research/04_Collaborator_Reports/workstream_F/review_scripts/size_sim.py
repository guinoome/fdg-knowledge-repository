"""Size of the M1/M2 tests on fair histories for variants NOT in the project's calibration set.
Uses the analytic normal z (the MC null converges to it) plus MC p with B=1000 for a check."""
import sys, time, json
import numpy as np
sys.path.insert(0, sys.argv[1])
from lotto_lab import backtest as bt
from lotto_lab.game import load_game
from lotto_lab.nullsim import uniform_draws, rng_for
from lotto_lab.strategies import HotCold, Markov, Gap, Logistic, PairScoring, Ensemble, Recency
game = load_game(sys.argv[1] + "/config/ul658.json")
n_sims = int(sys.argv[2]); B = int(sys.argv[3]); out = sys.argv[4]
strats = [Markov(10), Gap(0.3, -1), Gap(0.3, +1), HotCold(10, 0.3, +1), Recency(10, 0.3), Logistic(), PairScoring(200)]
n, t0 = 1576, 1000
t_idx = np.arange(t0, n)
rows = []
tic = time.time()
for s in range(n_sims):
    hist = uniform_draws(rng_for(999, "size", s), n)
    preds, scores = bt.run_period(hist, t_idx, strats, game, 10, 1234 + s, B, f"sz{s}")
    for sc in scores:
        rows.append({"sim": s, "key": sc.key, "m1_z": sc.m1["z"] if sc.m1 else None, "m1_p": sc.m1.get("p_mc") if sc.m1 else None,
                     "m2_z": sc.m2["z"], "m2_p": sc.m2.get("p_mc"),
                     "h1": [sc.halves["first"].get("m1_z"), sc.halves["second"].get("m1_z")]})
    if s == 0:
        print("first sim", round(time.time() - tic, 1), "s", flush=True)
json.dump(rows, open(out, "w"))
from scipy.stats import norm
for key in sorted({r["key"] for r in rows}):
    rr = [r for r in rows if r["key"] == key]
    for m in ("m1", "m2"):
        z = np.array([r[f"{m}_z"] for r in rr if r[f"{m}_z"] is not None])
        p = np.array([r[f"{m}_p"] for r in rr if r[f"{m}_p"] is not None])
        if z.size == 0: continue
        print(f"{key:30s} {m} n={z.size} mean z={z.mean():+.3f} sd z={z.std():.3f} rate p_mc<.05={np.mean(p<0.05):.3f} rate z>1.645={np.mean(z>1.645):.3f}")

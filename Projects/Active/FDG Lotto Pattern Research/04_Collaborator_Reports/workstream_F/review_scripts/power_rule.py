"""Power of hot(all,0.1) M1 under the ACTUAL confirmatory rule vs the reported single-test alpha=0.05."""
import sys
import numpy as np
from scipy.stats import norm
sys.path.insert(0, sys.argv[1])
from lotto_lab import power as pw, backtest as bt
from lotto_lab.nullsim import weighted_draws, incidence, rng_for
N, k, p = 58, 6, 6 / 58
n = 1576
def z_lin(pi, X):
    a, b = bt.log_gain_terms(pi, p)
    m, v = bt._linear_null_moments(a, k)
    return ((a * X).sum() - m) / v ** 0.5
sims = int(sys.argv[2])
dev = np.arange(200, 1000); hold = np.arange(1000, n); h1, h2 = hold[:288], hold[288:]
print("delta  single(p<.05)  p<.05/22  full-rule(p<.05/22 & dev z>0 & halves z>0)  [hot(all,0.1) M1]")
for delta in (0.1, 0.15, 0.2, 0.3, 0.5):
    r = np.zeros(3)
    for s in range(sims):
        rng = rng_for(77, "pw", delta, s)
        w = np.ones(N); w[rng.choice(N, 6, replace=False)] = 1 + delta
        d = weighted_draws(rng, n, w, k)
        C = pw._cum_counts(d, N)
        X = incidence(d, N).astype(float)
        zs = {}
        for name, idx in (("dev", dev), ("hold", hold), ("h1", h1), ("h2", h2)):
            zs[name] = z_lin(pw.fast_hot_all(C, idx, 0.1, k), X[idx])
        ph = norm.sf(zs["hold"])
        r[0] += ph < 0.05
        r[1] += ph < 0.05 / 22
        r[2] += (ph < 0.05 / 22) and zs["dev"] > 0 and zs["h1"] > 0 and zs["h2"] > 0
    print(f"{delta:5.2f}  {r[0]/sims:13.2f}  {r[1]/sims:8.2f}  {r[2]/sims:8.2f}")
# Oracle pi: proportional vs true Plackett-Luce inclusion probabilities
for delta in (0.1, 0.3, 0.5):
    w = np.ones(N); w[:6] = 1 + delta
    d = weighted_draws(np.random.default_rng(1), 400000, w, k)
    inc = incidence(d, N).mean(0)
    print(f"delta={delta}: true inclusion boosted {inc[:6].mean():.5f} vs proportional {6*(1+delta)/w.sum():.5f}; other {inc[6:].mean():.5f} vs {6/w.sum():.5f}")

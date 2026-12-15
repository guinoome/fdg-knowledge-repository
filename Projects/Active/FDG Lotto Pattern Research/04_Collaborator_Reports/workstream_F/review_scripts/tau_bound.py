"""Invert A01 properly: for a true relative spread r of per-number inclusion probabilities,
P(A01 <= observed 37.62)? The 95% upper bound is the largest r with that prob >= 0.05."""
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from lotto_lab.nullsim import weighted_draws, incidence
N, k, n, p = 58, 6, 1576, 6 / 58
obs = 37.623519
rng = np.random.default_rng(2026)
for r in (0.0, 0.006, 0.02, 0.03, 0.04, 0.05, 0.06):
    hits, taus = 0, []
    S = 2000
    for s in range(S):
        w = np.exp(rng.normal(0, 1, N) * r * 1.0)  # weights; calibrate actual inclusion spread below
        d = weighted_draws(rng, n, w, k)
        c = incidence(d, N).sum(0)
        a01 = ((c - n * p) ** 2 / (n * p)).sum()
        hits += a01 <= obs
        taus.append(w)
    # actual relative SD of inclusion probabilities for this weight spread (approx = r*(1-p) for small r)
    W = np.array(taus[:50]); 
    print(f"weight log-sd {r:.3f}: P(A01 <= {obs:.2f}) = {hits / S:.3f}")

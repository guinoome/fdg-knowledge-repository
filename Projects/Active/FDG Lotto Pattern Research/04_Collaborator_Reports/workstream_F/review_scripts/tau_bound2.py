import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from lotto_lab.nullsim import weighted_draws, incidence
N, k, n, p = 58, 6, 1576, 6 / 58
obs = 37.623519
rng = np.random.default_rng(7)
# fixed weight vector shape (standardised normal scores), scaled; exact inclusion probs by big simulation
z = rng.normal(size=N); z = (z - z.mean()) / z.std()
for r in (0.008, 0.010, 0.012, 0.014, 0.016):
    w = np.exp(r * z)
    inc = incidence(weighted_draws(np.random.default_rng(1), 300000, w, k), N).mean(0)
    rel_tau = inc.std() / p
    hits = 0; S = 4000
    for s in range(S):
        c = incidence(weighted_draws(rng, n, w, k), N).sum(0)
        hits += ((c - n * p) ** 2 / (n * p)).sum() <= obs
    print(f"relative tau ~ {rel_tau:.4f} (MC-noise floor ~{np.sqrt(p*(1-p)/300000)/p:.4f}): P(A01<=obs) = {hits/S:.3f}")

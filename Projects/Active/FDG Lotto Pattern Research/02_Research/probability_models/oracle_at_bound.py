"""Exploratory: what would the largest per-number bias the data still allows be worth?

Takes the simulated 95% upper bound on the spread of per-number probabilities from
the randomness audit, plants a bias of exactly that size (Plackett-Luce weights
exp(s*z), z standardised normal), lets an oracle that KNOWS the weights buy the
single most likely ticket, and computes that ticket's exact jackpot probability
(sum over the 720 orderings). Nobody can know the weights; this is a ceiling.

Run from the project root:  python 02_Research/probability_models/oracle_at_bound.py
"""
import itertools, json, math
from pathlib import Path
import numpy as np

h = json.loads(Path("02_Research/hypothesis_tests/randomness_audit.json").read_text(encoding="utf-8"))
het = h["exploratory"]["heterogeneity_sim"]
c, rel = het["pl_compression_factor"], het["relative_spread_upper"]
s = rel / c
perms = list(itertools.permutations(range(6)))
base = 1 / math.comb(58, 6)


def p_set(w, S):
    W = w.sum()
    tot = 0.0
    for o in perms:
        rem, p = W, 1.0
        for j in o:
            p *= w[S[j]] / rem
            rem -= w[S[j]]
        tot += p
    return tot


rng = np.random.default_rng(20261216)
r = []
for _ in range(300):
    z = rng.standard_normal(58)
    z = (z - z.mean()) / z.std()
    w = np.exp(s * z)
    r.append(p_set(w, list(np.argsort(-w)[:6])) / base)
r = np.array(r)
print(f"relative spread bound {rel:.4f} (log-weight scale {s:.5f})")
print(f"oracle's best ticket vs a fair ticket: x{r.mean():.3f} (5-95%: {np.percentile(r, 5):.3f}-{np.percentile(r, 95):.3f})")
print(f"jackpot odds for that ticket: about 1 in {math.comb(58, 6) / r.mean():,.0f} (fair: 1 in {math.comb(58, 6):,})")

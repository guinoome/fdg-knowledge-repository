import sys
import numpy as np
from math import comb, exp
from scipy.stats import poisson
sys.path.insert(0, sys.argv[1])
from lotto_lab import economics as ec, ledger as lg
from lotto_lab.game import load_game
from datetime import date, datetime, timezone
g = load_game(sys.argv[1] + "/config/ul658.json")
pmf = g.match_pmf()
for J, n in ((75e6, 1e6), (700e6, 2e6), (1.5e9, 8e6)):
    lam = (n - 1) * pmf[6]
    closed = pmf[6] * 0.8 * J * (1 - exp(-lam)) / lam
    print("jackpot tier", J, n, "harness", ec.tier_value(J, pmf[6], n, 0.2, 1e4), "closed form", closed)
# pool tier with tax threshold: brute force
for pool, m in ((1.5e6, 5), (1.4e6, 4)):
    for n in (5e5, 2e6, 8e6):
        lam = (n - 1) * pmf[m]
        w = np.arange(0, int(lam * 3 + 200))
        share = pool / (1 + w)
        brute = pmf[m] * (poisson.pmf(w, lam) * share * np.where(share > 1e4, 0.8, 1.0)).sum()
        print(f"tier {m} pool {pool:.0f} sold {n:.0f}: harness {ec.tier_value(pool, pmf[m], n, 0.2, 1e4):.6f} brute {brute:.6f}; mean winners {lam:.1f}, typical share {pool/(1+lam):,.0f}")
r = ec.expected_value(g, 75e6, 2e6); print("EV at 75M/2M sold", r["ev_php"], r["ev_by_tier"])
be = ec.break_even_jackpot(g, 2e6); print("break-even 2M sold", be, ec.expected_value(g, be, 2e6)["ev_php"])
# ledger cutoff and late flag
print("cutoff 2026-12-18", lg.draw_cutoff_utc(date(2026, 12, 18)))

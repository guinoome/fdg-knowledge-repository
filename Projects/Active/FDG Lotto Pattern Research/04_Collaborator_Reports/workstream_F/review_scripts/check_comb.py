import sys
from math import comb
from itertools import combinations
import numpy as np
sys.path.insert(0, sys.argv[1])
from lotto_lab.game import load_game
g = load_game(sys.argv[1] + "/config/ul658.json")
N, k = 58, 6
print("C(58,6)", comb(58, 6), g.total_combinations)
mc = [comb(6, m) * comb(52, 6 - m) for m in range(7)]
print("match counts", mc == g.match_counts(), mc)
pmf = np.array(mc) / comb(58, 6)
print("E matches", (np.arange(7) * pmf).sum(), 36 / 58)
# independent sum distribution via polynomial generating function in two variables
# count k-subsets with sum s: coefficient of x^k y^s in prod (1 + x y^v)
from collections import defaultdict
dp = [defaultdict(int) for _ in range(k + 1)]; dp[0][0] = 1
for v in range(1, N + 1):
    for j in range(k, 0, -1):
        for s, c in list(dp[j - 1].items()):
            dp[j][s + v] += c
print("sum counts equal", dict(dp[k]) == g.sum_counts())
# Monte Carlo check of odd/low/adjacent/decade/digit pmfs and group pmfs (1e6 draws)
rng = np.random.default_rng(123)
M = 1_000_000
d = np.sort(np.argsort(rng.random((M, N)), axis=1)[:, :k] + 1, axis=1)
odd = ((d % 2) == 1).sum(1); low = (d <= 29).sum(1); adj = (np.diff(d, axis=1) == 1).sum(1)
for name, x, th in (("odd", odd, g.group_count_pmf(29)), ("low", low, g.group_count_pmf(29)), ("adj", adj, g.consecutive_pmf())):
    emp = np.bincount(x, minlength=len(th))[: len(th)] / M
    print(name, "max abs diff", np.abs(emp - np.array(th)).max(), "sum th", sum(th))
# exact enumeration of consecutive pmf on a mid-size game 6/20 for formula
n2 = 20; cnt = np.zeros(6)
for c in combinations(range(1, n2 + 1), 6):
    cnt[sum(1 for a, b in zip(c, c[1:]) if b - a == 1)] += 1
th = [comb(5, j) * comb(n2 - 6 + 1, 6 - j) for j in range(6)]
print("consecutive formula 6/20 exact", list(cnt.astype(int)) == th)
# decade/digit expected totals: Monte Carlo
dec = np.bincount((d // 10).ravel(), minlength=6) / (M * k)
print("decade share emp", dec.round(5), "theory", (np.bincount(np.arange(1, 59) // 10) / 58).round(5))
dig = np.bincount((d % 10).ravel(), minlength=10) / (M * k)
print("digit share emp", dig.round(5), "theory", (np.bincount(np.arange(1, 59) % 10) / 58).round(5))
print("var matches", (((np.arange(7) - 36/58) ** 2) * pmf).sum(), g.var_matches_per_ticket())

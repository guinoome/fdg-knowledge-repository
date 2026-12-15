import sys, json, csv
import numpy as np
from itertools import combinations
from collections import Counter
from math import comb
sys.path.insert(0, sys.argv[1])
from lotto_lab import audit as au
from lotto_lab.game import load_game
from lotto_lab.data import load_canonical
game = load_game(sys.argv[1] + "/config/ul658.json")
ds = load_canonical(sys.argv[1] + "/01_Data/processed/draw_history.csv")
D = ds.draws.astype(int); n, N, k = D.shape[0], 58, 6; p = k / N
bat = au.Battery(game, n); obs = bat.stats(ds.draws)
mine = {}
sets = [set(r) for r in D]
c = np.array([sum(1 for s in sets if i in s) for i in range(1, N + 1)], float)
E = n * p
mine["A01"] = ((c - E) ** 2 / E).sum()
blocks = np.array_split(np.arange(n), 4)
tab = np.array([[sum(1 for t in b if i in sets[t]) for i in range(1, N + 1)] for b in blocks], float)
exp = tab.sum(1, keepdims=True) * tab.sum(0, keepdims=True) / tab.sum()
mine["A02"] = ((tab - exp) ** 2 / exp).sum()
pc = Counter(pr for s in sets for pr in combinations(sorted(s), 2))
Ep = n * comb(56, 4) / comb(58, 6)
allpairs = [pc.get(pr, 0) for pr in combinations(range(1, N + 1), 2)]
mine["A03"] = sum((o - Ep) ** 2 / Ep for o in allpairs); mine["A04"] = max(allpairs)
tc = Counter(tr for s in sets for tr in combinations(sorted(s), 3))
Et = n * comb(55, 3) / comb(58, 6)
mine["A05"] = sum((tc.get(tr, 0) - Et) ** 2 / Et for tr in combinations(range(1, N + 1), 3)); mine["A06"] = max(tc.values())
# A07 sum: with the project's own grouping (re-derived)
sums = D.sum(1); spmf = game.sum_pmf(); keys = sorted(spmf)
groups, cur, mass = [], [], 0
for s in keys:
    cur.append(s); mass += spmf[s]
    if mass * n >= 10: groups.append(cur); cur, mass = [], 0
groups[-1].extend(cur)
sc = Counter(sums.tolist())
mine["A07"] = sum((sum(sc.get(s, 0) for s in g) - n * sum(spmf[s] for s in g)) ** 2 / (n * sum(spmf[s] for s in g)) for g in groups)
print("A07 groups", len(groups), "first", groups[0][:3], "...", groups[0][-1], "last", groups[-1][0], "...", groups[-1][-1])
Ds = np.sort(D, 1)
lag = []
for L in range(1, 11):
    ov = np.array([len(sets[t] & sets[t - L]) for t in range(L, n)])
    lag.append((ov.mean() - 36 / 58) / np.sqrt(game.var_matches_per_ticket() / ov.size))
mine["A13"] = abs(lag[0]); mine["A14"] = (np.array(lag) ** 2).sum()
# A16 runs per number
z2 = 0
for i in range(1, N + 1):
    x = np.array([1 if i in s else 0 for s in sets]); n1 = x.sum(); n0 = n - n1
    R = 1 + (x[1:] != x[:-1]).sum(); mu = 2 * n0 * n1 / n + 1; var = 2 * n0 * n1 * (2 * n0 * n1 - n) / (n * n * (n - 1))
    z2 += (R - mu) ** 2 / var
mine["A16"] = z2
mx = 0
for i in range(1, N + 1):
    x = np.array([1 if i in s else 0 for s in sets]); S = np.cumsum(x - p) / np.sqrt(n * p * (1 - p)); mx = max(mx, np.abs(S).max())
mine["A17"] = mx
pos = np.zeros((6, N))
for r in D:
    for j, v in enumerate(r): pos[j, v - 1] += 1
mine["A18"] = ((pos - n / N) ** 2 / (n / N)).sum()
M = np.array([[len(a & b) for b in sets] for a in sets[:]]) if False else None
cnt = 0
X = np.zeros((n, N)); X[np.arange(n)[:, None], D - 1] = 1
G = X @ X.T; cnt = int((np.triu(G, 1) >= 5).sum())
mine["A19"] = cnt
for j, tid in enumerate(au.TEST_IDS):
    if tid in mine:
        print(tid, "harness", round(float(obs[j]), 6), "independent", round(float(mine[tid]), 6), "OK" if abs(obs[j] - mine[tid]) < 1e-6 * max(1, abs(mine[tid])) else "DIFF")
# compare with stored audit output
st = json.load(open(sys.argv[1] + "/02_Research/hypothesis_tests/randomness_audit.json", encoding="utf-8"))
print("stored observed equal recomputed:", all(abs(r["observed"] - float(o)) < 1e-6 * max(1, abs(o)) for r, o in zip(st["tests"], obs)))
for r in st["tests"]:
    print(r["test_id"], f"obs={r['observed']:.3f} null_mean={r['null_mean']:.3f} sd={r['null_sd']:.3f} p={r['p_mc']:.4f} holm={r['p_holm']:.3f}")
print("A17 correlation with A01 in stored null:", np.corrcoef(np.load(sys.argv[2])[:, [0, 16]].T)[0, 1])
nl = np.load(sys.argv[2])
print("null corr matrix A01 vs others >0.3:", [(au.TEST_IDS[j], round(np.corrcoef(nl[:, 0], nl[:, j])[0, 1], 2)) for j in range(19) if abs(np.corrcoef(nl[:, 0], nl[:, j])[0, 1]) > 0.3])
print("distinct values in null per test:", {au.TEST_IDS[j]: len(np.unique(nl[:, j])) for j in (3, 5, 18)})

"""Workstream C: theoretical probabilities, checked by an independent method
(brute-force enumeration on a small game, hand values on the real one)."""
from collections import Counter
from itertools import combinations
from math import comb

import pytest


def test_ultra_lotto_sample_space(game):
    assert game.n_numbers == 58 and game.k_drawn == 6
    assert game.total_combinations == 40_475_358


def test_ultra_lotto_match_counts_by_hand(game):
    # C(6,m) * C(52, 6-m): C(52,6)=20,358,520; 6*C(52,5)=6*2,598,960; 15*C(52,4)=15*270,725;
    # 20*C(52,3)=20*22,100; 15*C(52,2)=15*1,326; 6*52; 1
    assert game.match_counts() == [20_358_520, 15_593_760, 4_060_875, 442_000, 19_890, 312, 1]
    assert sum(game.match_counts()) == 40_475_358


def test_expected_matches(game):
    pmf = game.match_pmf()
    assert sum(m * p for m, p in enumerate(pmf)) == pytest.approx(36 / 58, abs=1e-12)
    var = sum((m - 36 / 58) ** 2 * p for m, p in enumerate(pmf))
    assert var == pytest.approx(game.var_matches_per_ticket(), abs=1e-12)


def test_pair_and_triple_probabilities(game):
    assert game.pair_prob() == pytest.approx(comb(56, 4) / comb(58, 6))
    assert game.triple_prob() == pytest.approx(comb(55, 3) / comb(58, 6))


def test_small_game_against_enumeration(small_game):
    g = small_game
    combos = list(combinations(range(1, g.n_numbers + 1), g.k_drawn))
    assert len(combos) == g.total_combinations
    sums = Counter(sum(c) for c in combos)
    assert g.sum_counts() == dict(sums)
    adj = Counter(sum(1 for a, b in zip(c, c[1:]) if b - a == 1) for c in combos)
    pmf = g.consecutive_pmf()
    for j in range(g.k_drawn):
        assert pmf[j] == pytest.approx(adj.get(j, 0) / len(combos))
    odd = Counter(sum(1 for x in c if x % 2) for c in combos)
    gp = g.group_count_pmf(5)
    for j in range(g.k_drawn + 1):
        assert gp[j] == pytest.approx(odd.get(j, 0) / len(combos))
    ticket = (1, 2, 3)
    m = Counter(len(set(ticket) & set(c)) for c in combos)
    assert g.match_counts() == [m.get(j, 0) for j in range(g.k_drawn + 1)]


def test_ultra_lotto_sum_distribution(game):
    sc = game.sum_counts()
    assert sum(sc.values()) == 40_475_358
    assert min(sc) == 21 and max(sc) == 333
    mean = sum(s * c for s, c in sc.items()) / 40_475_358
    assert mean == pytest.approx(177.0)

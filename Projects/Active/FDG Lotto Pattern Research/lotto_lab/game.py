"""Game specification and exact combinatorics for k-of-N lotto games.

Everything here is exact integer combinatorics. Nothing depends on historical
data: these are the null-model facts every backtest is compared against.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from math import comb
from pathlib import Path


@dataclass(frozen=True)
class GameSpec:
    game_id: str
    name: str
    n_numbers: int          # N: numbers 1..N
    k_drawn: int            # k: numbers drawn per draw (and per ticket)
    ticket_price_php: float
    prize_tax_rate: float
    prize_tax_threshold_php: float
    prizes: dict
    raw: dict = field(default_factory=dict, compare=False, repr=False)

    # ---- basic null-model quantities -------------------------------------------------
    @property
    def p_incl(self) -> float:
        """Probability a given number is in a fair draw: k/N."""
        return self.k_drawn / self.n_numbers

    @property
    def total_combinations(self) -> int:
        return comb(self.n_numbers, self.k_drawn)

    def match_counts(self, ticket_size: int | None = None) -> list[int]:
        """Exact number of possible draws giving m matches with one ticket, m=0..k."""
        t = self.k_drawn if ticket_size is None else ticket_size
        n, k = self.n_numbers, self.k_drawn
        return [comb(t, m) * comb(n - t, k - m) for m in range(0, min(t, k) + 1)]

    def match_pmf(self, ticket_size: int | None = None) -> list[float]:
        total = self.total_combinations
        return [c / total for c in self.match_counts(ticket_size)]

    def expected_matches_per_ticket(self) -> float:
        return self.k_drawn * self.k_drawn / self.n_numbers

    def var_matches_per_ticket(self) -> float:
        n, k = self.n_numbers, self.k_drawn
        return k * (k / n) * ((n - k) / n) * ((n - k) / (n - 1))

    def pair_prob(self) -> float:
        """P(a specific pair of numbers both appear in one draw)."""
        n, k = self.n_numbers, self.k_drawn
        return k * (k - 1) / (n * (n - 1))

    def triple_prob(self) -> float:
        n, k = self.n_numbers, self.k_drawn
        return k * (k - 1) * (k - 2) / (n * (n - 1) * (n - 2))

    def group_count_pmf(self, group_size: int) -> list[float]:
        """P(j of the k drawn numbers fall in a fixed group of `group_size` numbers)."""
        n, k, g = self.n_numbers, self.k_drawn, group_size
        total = self.total_combinations
        return [comb(g, j) * comb(n - g, k - j) / total for j in range(0, k + 1)]

    def consecutive_pmf(self) -> list[float]:
        """P(exactly j adjacent pairs, e.g. 14-15, in a sorted draw), j=0..k-1.

        Number of k-subsets of [N] with exactly j adjacencies = C(k-1, j) * C(N-k+1, k-j).
        """
        n, k = self.n_numbers, self.k_drawn
        total = self.total_combinations
        return [comb(k - 1, j) * comb(n - k + 1, k - j) / total for j in range(0, k)]

    def sum_counts(self) -> dict[int, int]:
        """Exact count of k-subsets of 1..N with each possible sum (dynamic programme)."""
        n, k = self.n_numbers, self.k_drawn
        max_sum = sum(range(n - k + 1, n + 1))
        # dp[j][s] = number of j-subsets of the numbers processed so far with sum s
        dp = [[0] * (max_sum + 1) for _ in range(k + 1)]
        dp[0][0] = 1
        for v in range(1, n + 1):
            for j in range(min(k, v), 0, -1):
                row, prev = dp[j], dp[j - 1]
                for s in range(max_sum, v - 1, -1):
                    if prev[s - v]:
                        row[s] += prev[s - v]
        return {s: c for s, c in enumerate(dp[k]) if c}

    def sum_pmf(self) -> dict[int, float]:
        total = self.total_combinations
        return {s: c / total for s, c in self.sum_counts().items()}


def load_game(path: str | Path) -> GameSpec:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return GameSpec(
        game_id=raw["game_id"],
        name=raw["name"],
        n_numbers=int(raw["n_numbers"]),
        k_drawn=int(raw["k_drawn"]),
        ticket_price_php=float(raw["ticket_price_php"]),
        prize_tax_rate=float(raw["prize_tax_rate"]),
        prize_tax_threshold_php=float(raw["prize_tax_threshold_php"]),
        prizes=raw["prizes"],
        raw=raw,
    )

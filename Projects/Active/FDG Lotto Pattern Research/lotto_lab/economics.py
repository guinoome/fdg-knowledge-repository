"""Expected value per ticket, break-even jackpot, and the one lever that does not
need prediction: avoiding combinations other players pick (prize sharing).

Pool tiers are pari-mutuel: one winning ticket's share is pool / (1 + W), where W
other tickets also win. W ~ Poisson((n_sold - 1) * p_tier) if other players pick
uniformly at random. Tickets sold per draw is NOT published in the archive used
here, so it is a sensitivity parameter, not a fact.
"""
from __future__ import annotations

import numpy as np
from scipy.stats import poisson

from .game import GameSpec


def tier_value(pool: float, p_tier: float, n_sold: float, tax_rate: float, threshold: float) -> float:
    lam = max((n_sold - 1.0) * p_tier, 0.0)
    if lam < 1e-12:
        share = pool
        return p_tier * share * (1 - tax_rate * (share > threshold))
    hi = int(lam + 12 * lam ** 0.5 + 40)
    w = np.arange(0, hi + 1)
    pmf = poisson.pmf(w, lam)
    share = pool / (1.0 + w)
    net = share * (1 - tax_rate * (share > threshold))
    return float(p_tier * (pmf * net).sum())


def expected_value(game: GameSpec, jackpot: float, n_sold: float) -> dict:
    pmf = game.match_pmf()
    tax, thr = game.prize_tax_rate, game.prize_tax_threshold_php
    pr = game.prizes
    parts = {}
    for m_str, spec in pr.items():
        m = int(m_str)
        if spec["type"] == "fixed":
            amt = float(spec["amount_php"])
            parts[m] = pmf[m] * amt * (1 - tax * (amt > thr))
        elif spec["type"] == "pool_shared":
            parts[m] = tier_value(float(spec["pool_php"]), pmf[m], n_sold, tax, thr)
        elif spec["type"] == "jackpot":
            parts[m] = tier_value(float(jackpot), pmf[m], n_sold, tax, thr)
    ev = sum(parts.values())
    return {"jackpot_php": jackpot, "tickets_sold": n_sold, "ev_by_tier": {str(k): v for k, v in parts.items()},
            "ev_php": ev, "price_php": game.ticket_price_php, "net_php": ev - game.ticket_price_php,
            "return_per_peso": ev / game.ticket_price_php}


def break_even_jackpot(game: GameSpec, n_sold: float) -> float | None:
    lo, hi = 0.0, 1e12
    if expected_value(game, hi, n_sold)["ev_php"] < game.ticket_price_php:
        return None
    for _ in range(80):
        mid = (lo + hi) / 2
        if expected_value(game, mid, n_sold)["ev_php"] >= game.ticket_price_php:
            hi = mid
        else:
            lo = mid
    return hi


def ev_table(game: GameSpec, jackpots: list[float], sold: list[float]) -> dict:
    return {"rows": [expected_value(game, j, s) for j in jackpots for s in sold],
            "break_even": [{"tickets_sold": s, "jackpot_php": break_even_jackpot(game, s)} for s in sold],
            "no_sharing_upper_bound": [expected_value(game, j, 1.0) for j in jackpots]}


def sharing_signal(draws: np.ndarray, winners: list[int | None], threshold: int = 31,
                   n_perm: int = 20000, seed: int = 0) -> dict:
    """Exploratory: do jackpot-hit draws contain more 'birthday' numbers (<= 31)?

    If players picked uniformly, whether a draw has a jackpot winner would not
    depend on which numbers were drawn. Over-representation of low numbers among
    hit draws would suggest players crowd those numbers, so a ticket avoiding them
    would share less often. It changes the expected payout if you win, never the
    chance of winning. Permutation test on hit labels."""
    w = np.array([-1 if x is None else x for x in winners])
    ok = w >= 0
    low = (np.sort(draws, axis=1) <= threshold).sum(1)[ok]
    hit = (w[ok] > 0)
    obs = low[hit].mean() - low.mean()
    rng = np.random.default_rng(seed)
    null = np.empty(n_perm)
    nh = int(hit.sum())
    for i in range(n_perm):
        null[i] = low[rng.choice(low.size, nh, replace=False)].mean() - low.mean()
    p = (1 + (null >= obs).sum()) / (n_perm + 1)
    multi = w[ok] >= 2
    return {"threshold": threshold, "n_draws": int(ok.sum()), "n_hit_draws": nh,
            "mean_low_all": float(low.mean()), "mean_low_hit": float(low[hit].mean()),
            "mean_low_multi_winner": float(low[multi].mean()) if multi.any() else None,
            "n_multi_winner_draws": int(multi.sum()), "p_one_sided": float(p),
            "expected_low_fair": float(6 * threshold / 58)}

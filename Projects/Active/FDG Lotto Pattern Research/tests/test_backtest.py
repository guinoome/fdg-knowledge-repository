"""The properties that make a "beats random?" verdict trustworthy:
no look-ahead, frozen predictions, a correct null, and real detection power."""
import numpy as np
import pytest

from lotto_lab import backtest as bt
from lotto_lab.nullsim import rng_for, uniform_draws, weighted_draws
from lotto_lab.strategies import HotCold, Strategy, Uniform, make_context, registry


@pytest.fixture(scope="module")
def history():
    return uniform_draws(np.random.default_rng(42), 320)


def test_context_is_a_read_only_copy_without_the_future(game, history):
    ctx = make_context(history, 100, game, np.random.default_rng(0))
    assert ctx.past.shape == (100, 6)
    assert ctx.past.base is None or ctx.past.base.shape[0] == 100     # no view onto the full history
    with pytest.raises(ValueError):
        ctx.past[0, 0] = 1
    assert ctx.X.shape == (100, 58)


def _leaks(strategy, history, game, t_idx, cuts, seed=1, K=3):
    """For every cut c: change all draws from c onward and regenerate the whole sequence with state
    carried from the first target. Predictions for every target <= c must be bit-identical.
    Returns the list of (cut, what) that differed."""
    base = bt.generate(history, t_idx, strategy, game, K, seed=seed)
    bad = []
    for c in cuts:
        altered = history.copy()
        altered[c:] = uniform_draws(np.random.default_rng(1000 + int(c)), history.shape[0] - c)
        sub = t_idx[t_idx <= c]
        b = bt.generate(altered, sub, strategy, game, K, seed=seed)
        if not np.array_equal(base.tickets[: sub.size], b.tickets):
            bad.append((int(c), "tickets"))
        if base.pi is not None and not np.array_equal(base.pi[: sub.size], b.pi):
            bad.append((int(c), "pi"))
    return bad


@pytest.mark.parametrize("key", [s.key for fam in registry().values() for s in fam])
def test_no_method_can_see_the_future(game, history, key):
    """Every target, not only the first: altering the future never changes a past prediction."""
    s = next(s for fam in registry().values() for s in fam if s.key == key)
    t_idx = np.arange(250, 262)
    assert _leaks(s, history, game, t_idx, cuts=t_idx) == []


def test_leakage_check_catches_an_off_by_one_context(game, history, monkeypatch):
    """Negative control: if the context wrongly included the target row, the check must fail."""
    from lotto_lab.strategies import Context

    def leaky_context(full, t, game_, rng, label=""):
        past = np.array(full[: t + 1], copy=True)           # BUG on purpose: includes draw t
        past.setflags(write=False)
        return Context(past=past, game=game_, rng=rng, target_label=label)

    monkeypatch.setattr(bt, "make_context", leaky_context)
    t_idx = np.arange(250, 262)
    assert _leaks(HotCold(10, 0.3, +1), history, game, t_idx, cuts=t_idx) != []


def test_leakage_check_spans_a_logistic_refit_boundary(game):
    from lotto_lab.strategies import Ensemble, Logistic
    hist = uniform_draws(np.random.default_rng(42), 420)
    t_idx = np.arange(250, 360)          # Logistic refits every 100 targets from the first one: refit at 350
    for s in (Logistic(), Ensemble()):
        assert _leaks(s, hist, game, t_idx, cuts=[300, 349, 350, 355]) == []


@pytest.mark.parametrize("key", [s.key for fam in registry().values() for s in fam])
def test_every_method_outputs_valid_tickets(game, history, key):
    s = next(s for fam in registry().values() for s in fam if s.key == key)
    ps = bt.generate(history, np.arange(300, 305), s, game, 10, seed=3)
    assert ps.tickets.shape == (5, 10, 6)
    for tk in ps.tickets:
        bt.validate_tickets(tk, game)
    if ps.pi is not None:
        assert np.allclose(ps.pi.sum(1), 6) and (ps.pi > 0).all() and (ps.pi < 1).all()
    again = bt.generate(history, np.arange(300, 305), s, game, 10, seed=3)
    assert np.array_equal(ps.tickets, again.tickets)                    # reproducible from the seed


def test_frozen_predictions_cannot_be_changed(game, history):
    ps = bt.generate(history, np.arange(300, 310), Uniform(), game, 2, seed=1)
    ps.tickets[0, 0] = np.array([1, 2, 3, 4, 5, 6])
    with pytest.raises(RuntimeError):
        bt.score(ps, history, game, None)


def test_uniform_forecast_has_zero_log_gain(game, history):
    ps = bt.generate(history, np.arange(250, 320), Uniform(), game, 2, seed=1)
    sc = bt.score(ps, history, game, None)
    assert sc.m1["observed"] == pytest.approx(0.0, abs=1e-9)


def test_analytic_null_matches_monte_carlo(game, history):
    s = HotCold(20, 0.3, +1)
    t_idx = np.arange(200, 320)
    ps = bt.generate(history, t_idx, s, game, 10, seed=1)
    nidx = bt.null_indices(game, len(t_idx), 4000, 1, "t")
    a, b = bt.log_gain_terms(ps.pi, game.p_incl)
    mc = bt._gather_sum(a, nidx) + b.sum()
    mean, var = bt._linear_null_moments(a, game.k_drawn)
    assert mc.mean() == pytest.approx(mean + b.sum(), abs=4 * var ** 0.5 / np.sqrt(4000))
    assert mc.std() == pytest.approx(var ** 0.5, rel=0.06)
    assert mean + b.sum() < 0                                            # proper score: no free gain


class Oracle(Strategy):
    """Positive control. Cheats by holding the full history; the harness must flag it."""
    family, kind = "oracle", "tickets"

    def __init__(self, full):
        super().__init__()
        self.full = full

    def tickets(self, ctx, K, pi=None):
        return np.tile(np.sort(self.full[ctx.t]), (K, 1))


def test_harness_detects_a_real_edge(game, history):
    t_idx = np.arange(250, 320)
    ps = bt.generate(history, t_idx, Oracle(history), game, 1, seed=1)
    sc = bt.score(ps, history, game, bt.null_indices(game, len(t_idx), 2000, 1, "o"))
    assert sc.m2["p_mc"] < 0.001 and sc.tiers["ge6"] == len(t_idx)


def test_harness_detects_a_learnable_bias(game):
    w = np.ones(58)
    w[:6] = 1.8
    hist = weighted_draws(np.random.default_rng(3), 800, w)
    t_idx = np.arange(300, 800)
    ps = bt.generate(hist, t_idx, HotCold(None, 0.3, +1), game, 10, seed=1)
    sc = bt.score(ps, hist, game, bt.null_indices(game, len(t_idx), 2000, 1, "b"))
    assert sc.m1["p_mc"] < 0.01 and sc.m2["p_mc"] < 0.01


def test_fair_lottery_false_positive_rate(game):
    """Linear-score test p-values on fair data: about 5% below 0.05."""
    rng = np.random.default_rng(10)
    T, N, k = 300, 58, 6
    pvals = []
    for s in range(300):
        A = rng.normal(size=(T, N))
        X = np.zeros((T, N))
        idx = np.argsort(rng.random((T, N)), axis=1)[:, :k]
        X[np.arange(T)[:, None], idx] = 1
        mean, var = bt._linear_null_moments(A, k)
        z = ((A * X).sum() - mean) / var ** 0.5
        pvals.append(z)
    rate = np.mean(np.array(pvals) > 1.6449)
    assert 0.02 < rate < 0.09

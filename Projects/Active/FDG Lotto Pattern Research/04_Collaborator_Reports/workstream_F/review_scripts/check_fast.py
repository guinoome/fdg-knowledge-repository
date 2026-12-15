import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from lotto_lab import power as pw, backtest as bt
from lotto_lab.game import load_game
from lotto_lab.nullsim import weighted_draws, uniform_draws
from lotto_lab.strategies import HotCold, BayesShrink, make_context
g = load_game(sys.argv[1] + "/config/ul658.json")
for name, hist in (("biased", weighted_draws(np.random.default_rng(4), 1576, np.r_[np.full(6, 1.3), np.ones(52)])),
                   ("fair", uniform_draws(np.random.default_rng(5), 1576))):
    t = np.arange(1000, 1576)
    C = pw._cum_counts(hist, 58)
    fh, fb = pw.fast_hot_all(C, t, 0.1, 6), pw.fast_bayes_all(C, t, 6 / 58, 6)
    rh = np.array([HotCold(None, 0.1, +1).predict(make_context(hist, int(i), g, np.random.default_rng(0))) for i in t])
    rb = np.array([BayesShrink(None).predict(make_context(hist, int(i), g, np.random.default_rng(0))) for i in t])
    print(name, "hot max|diff|", np.abs(fh - rh).max(), " bayes max|diff|", np.abs(fb - rb).max(), " bayes uniform-at-target frac", np.mean(np.all(np.isclose(rb, 6/58), axis=1)))

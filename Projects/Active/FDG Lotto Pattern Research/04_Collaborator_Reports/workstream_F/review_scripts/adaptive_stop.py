"""Counterexample to 'the redraw null is exact for any method': a causal (no look-ahead)
strategy that switches to the uniform forecast once its own running M1 z exceeds 2.
Under H0 the harness's fixed-predictions null then over-rejects. Uses the harness's
own _linear_null_moments; normal z (MC null converges to it)."""
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from lotto_lab import backtest as bt
rng = np.random.default_rng(11)
N, k, p, T, S = 58, 6, 6 / 58, 576, 2000
fp_fixed = fp_adapt = 0
for s in range(S):
    X = np.zeros((T, N)); X[np.arange(T)[:, None], np.argsort(rng.random((T, N)), 1)[:, :k]] = 1
    A = rng.normal(0, 0.3, (T, N))                # some non-uniform log-odds forecast per target
    num = 0.0; var = 0.0; stopped = False; Ause = A.copy()
    for t in range(T):
        if stopped:
            Ause[t] = 0.0; continue                 # uniform forecast from now on: a_t = 0
        m, v = bt._linear_null_moments(A[t:t + 1], k)
        num += (A[t] * X[t]).sum() - m; var += v
        if t >= 30 and num / var ** 0.5 > 2.0:
            stopped = True
    m, v = bt._linear_null_moments(Ause, k)
    z = ((Ause * X).sum() - m) / v ** 0.5
    fp_adapt += z > 1.645
    m, v = bt._linear_null_moments(A, k); fp_fixed += ((A * X).sum() - m) / v ** 0.5 > 1.645
print(f"fair data, nominal 0.05: non-adaptive forecast rejects {fp_fixed / S:.3f}; stop-when-ahead forecast rejects {fp_adapt / S:.3f}")

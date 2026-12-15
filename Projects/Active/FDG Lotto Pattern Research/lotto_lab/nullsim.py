"""Draw simulators: the fair-lottery null model and planted-bias alternatives."""
from __future__ import annotations

import hashlib

import numpy as np


def derive_seed(master: int, *labels: object) -> np.random.SeedSequence:
    """Stable, label-specific seed (Python's hash() is salted, so use SHA-256)."""
    h = hashlib.sha256("|".join(str(x) for x in labels).encode()).digest()
    return np.random.SeedSequence([master, int.from_bytes(h[:8], "little")])


def rng_for(master: int, *labels: object) -> np.random.Generator:
    return np.random.default_rng(derive_seed(master, *labels))


MAX_KEYS_PER_BLOCK = 1 << 24      # 16.7M float32 keys (~64 MB) per block


def _subset_block(rng: np.random.Generator, shape: tuple[int, ...], n: int, k: int) -> np.ndarray:
    keys = rng.random(shape + (n,), dtype=np.float32)
    sel = np.argpartition(keys, k - 1, axis=-1)[..., :k]
    order = np.argsort(np.take_along_axis(keys, sel, axis=-1), axis=-1)
    return np.take_along_axis(sel, order, axis=-1).astype(np.int8 if n < 128 else np.int16)


def random_subset_indices(rng: np.random.Generator, shape: tuple[int, ...], n: int, k: int) -> np.ndarray:
    """Uniform random k-subsets of range(n), zero-based, in uniformly random order.

    Ordering the k smallest of n iid uniform keys gives a uniform random ordered
    sample without replacement (equivalent to drawing balls one at a time).

    Large requests are generated in consecutive blocks along the first axis from
    the same generator, so memory stays bounded; the result is still a fixed
    function of the seed. Requests of at most MAX_KEYS_PER_BLOCK keys are a single
    block (bit-identical to the unblocked version).
    """
    total = int(np.prod(shape)) * n
    if total <= MAX_KEYS_PER_BLOCK or len(shape) == 0:
        return _subset_block(rng, shape, n, k)
    per_row = total // shape[0]
    rows = max(1, MAX_KEYS_PER_BLOCK // per_row)
    out = np.empty(shape + (k,), dtype=np.int8 if n < 128 else np.int16)
    for s in range(0, shape[0], rows):
        e = min(shape[0], s + rows)
        out[s:e] = _subset_block(rng, (e - s,) + tuple(shape[1:]), n, k)
    return out


def uniform_draws(rng: np.random.Generator, n_draws: int, n: int = 58, k: int = 6) -> np.ndarray:
    """Fair draws: (n_draws, k) array of 1-based numbers in draw order."""
    return random_subset_indices(rng, (n_draws,), n, k).astype(np.int16) + 1


def weighted_draws(rng: np.random.Generator, n_draws: int, weights: np.ndarray, k: int = 6) -> np.ndarray:
    """Biased draws by successive sampling (Plackett-Luce): at each pick, a remaining
    ball is chosen with probability proportional to its weight. Models a physical
    ball bias. With all weights equal this is exactly the fair null.
    """
    w = np.asarray(weights, dtype=np.float64)
    keys = rng.exponential(size=(n_draws, w.size)) / w
    sel = np.argpartition(keys, k - 1, axis=1)[:, :k]
    order = np.argsort(np.take_along_axis(keys, sel, axis=1), axis=1)
    return np.take_along_axis(sel, order, axis=1).astype(np.int16) + 1


def incidence(draws: np.ndarray, n: int) -> np.ndarray:
    """(n_draws, n) 0/1 matrix: incidence[t, i-1] = 1 if number i drawn at t."""
    x = np.zeros((draws.shape[0], n), dtype=np.uint8)
    rows = np.repeat(np.arange(draws.shape[0]), draws.shape[1])
    x[rows, draws.reshape(-1).astype(np.int64) - 1] = 1
    return x

"""Random sampling for ML: seeding, splitting, bootstrapping and simulation.

Topic: reproducible randomness with numpy.random.default_rng, independent
streams, common distributions, choice/shuffle, train/validation splits,
bootstrap, synthetic datasets, Monte Carlo and stdlib random.

AI Examples 061-070.
"""

import random

import numpy as np
import pytest
from numpy.typing import NDArray

type FloatArray = NDArray[np.float64]
type IntArray = NDArray[np.int_]


# AI Example 061: Seeding a Generator makes experiments reproducible
def init_weights(seed: int, shape: tuple[int, int]) -> FloatArray:
    # Passing a seed (not using global state) is the recommended pattern.
    rng = np.random.default_rng(seed)
    return rng.normal(0.0, 0.1, size=shape)


def test_061_default_rng_seed_reproducibility() -> None:
    a = init_weights(42, (3, 2))
    b = init_weights(42, (3, 2))
    c = init_weights(43, (3, 2))
    np.testing.assert_array_equal(a, b)  # same seed -> bit-identical
    assert not np.array_equal(a, c)  # different seed -> different draw
    # A generator is stateful: consecutive calls continue the stream.
    rng = np.random.default_rng(0)
    first, second = rng.random(3), rng.random(3)
    assert not np.array_equal(first, second)
    np.testing.assert_array_equal(np.concatenate([first, second]), np.random.default_rng(0).random(6))


# AI Example 062: Spawning independent streams (e.g. one per worker)
def worker_streams(seed: int, n: int) -> list[np.random.Generator]:
    return np.random.default_rng(seed).spawn(n)


def test_062_spawn_independent_streams() -> None:
    streams = worker_streams(7, 3)
    draws = [s.random(5) for s in streams]
    # Streams differ from each other...
    assert not np.array_equal(draws[0], draws[1])
    assert not np.array_equal(draws[1], draws[2])
    # ...but the whole family is reproducible from the parent seed.
    again = [s.random(5) for s in worker_streams(7, 3)]
    for d1, d2 in zip(draws, again, strict=True):
        np.testing.assert_array_equal(d1, d2)
    # SeedSequence.spawn is the lower-level equivalent.
    children = np.random.SeedSequence(7).spawn(2)
    assert len(children) == 2
    assert children[0].spawn_key != children[1].spawn_key


# AI Example 063: Normal, uniform and integer draws
def test_063_normal_uniform_integers() -> None:
    rng = np.random.default_rng(0)
    normal = rng.normal(loc=2.0, scale=0.5, size=20_000)
    assert normal.mean() == pytest.approx(2.0, abs=0.02)
    assert normal.std() == pytest.approx(0.5, abs=0.02)

    uniform = rng.uniform(-1.0, 1.0, size=(100, 3))
    assert uniform.shape == (100, 3)
    assert uniform.min() >= -1.0 and uniform.max() < 1.0  # high is exclusive

    ints = rng.integers(0, 10, size=1000)  # high exclusive by default
    assert ints.min() >= 0 and ints.max() <= 9
    assert set(np.unique(ints)) == set(range(10))
    inclusive = rng.integers(0, 3, size=200, endpoint=True)
    assert inclusive.max() == 3


# AI Example 064: choice with/without replacement and probabilities
def test_064_choice_replacement_and_p() -> None:
    rng = np.random.default_rng(1)
    pop = np.arange(10)
    no_repl = rng.choice(pop, size=10, replace=False)
    assert sorted(no_repl.tolist()) == list(range(10))  # a permutation
    with pytest.raises(ValueError):
        rng.choice(pop, size=11, replace=False)  # cannot oversample

    with_repl = rng.choice(pop, size=50, replace=True)
    assert len(set(with_repl.tolist())) < 50  # duplicates are guaranteed (pigeonhole)

    # p= weights: class-imbalanced sampling.
    labels = rng.choice(["cat", "dog"], size=5000, p=[0.9, 0.1])
    assert (labels == "cat").mean() == pytest.approx(0.9, abs=0.03)
    with pytest.raises(ValueError):
        rng.choice(["a", "b"], p=[0.5, 0.6])  # probabilities must sum to 1


# AI Example 065: shuffle (in place) vs permutation (copy)
def test_065_shuffle_and_permutation() -> None:
    rng = np.random.default_rng(2)
    x = np.arange(20)
    perm = rng.permutation(x)
    np.testing.assert_array_equal(x, np.arange(20))  # input untouched
    assert not np.array_equal(perm, x)
    np.testing.assert_array_equal(np.sort(perm), x)

    y = np.arange(20)
    rng.shuffle(y)  # in place, returns None
    np.testing.assert_array_equal(np.sort(y), x)

    # Shuffle features and labels with ONE index permutation to keep pairs aligned.
    feats = np.arange(10).reshape(5, 2)
    labels = np.array([0, 1, 2, 3, 4])
    idx = rng.permutation(len(labels))
    np.testing.assert_array_equal(feats[idx][:, 0] // 2, labels[idx])


# AI Example 066: Train/validation split from a seeded permutation
def train_val_split(n: int, val_fraction: float, seed: int) -> tuple[IntArray, IntArray]:
    idx = np.random.default_rng(seed).permutation(n)
    n_val = int(round(n * val_fraction))
    return idx[n_val:], idx[:n_val]


def test_066_train_val_split() -> None:
    train, val = train_val_split(100, 0.2, seed=0)
    assert len(train) == 80 and len(val) == 20
    assert set(train).isdisjoint(val)  # no leakage between splits
    assert set(train) | set(val) == set(range(100))  # nothing lost
    train2, val2 = train_val_split(100, 0.2, seed=0)
    np.testing.assert_array_equal(train, train2)
    np.testing.assert_array_equal(val, val2)
    train3, _ = train_val_split(100, 0.2, seed=1)
    assert not np.array_equal(train, train3)


# AI Example 067: Bootstrap resampling of the mean
def bootstrap_means(data: FloatArray, n_boot: int, seed: int) -> FloatArray:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(data), size=(n_boot, len(data)))  # with replacement
    return data[idx].mean(axis=1)


def test_067_bootstrap_resampling_mean() -> None:
    rng = np.random.default_rng(3)
    data = rng.normal(10.0, 2.0, size=100)
    means = bootstrap_means(data, n_boot=2000, seed=4)
    assert means.shape == (2000,)
    assert means.mean() == pytest.approx(data.mean(), abs=0.05)
    # Bootstrap standard error approximates the analytic std / sqrt(n).
    assert means.std() == pytest.approx(data.std() / np.sqrt(len(data)), rel=0.1)
    lo, hi = np.percentile(means, [2.5, 97.5])  # 95% confidence interval
    assert lo < data.mean() < hi


# AI Example 068: Random Gaussian blobs dataset
def make_blobs(
    centers: FloatArray, n_per_class: int, std: float, seed: int
) -> tuple[FloatArray, IntArray]:
    rng = np.random.default_rng(seed)
    x = np.concatenate([rng.normal(c, std, size=(n_per_class, len(c))) for c in centers])
    y = np.repeat(np.arange(len(centers)), n_per_class)
    return x, y


def test_068_gaussian_blobs_dataset() -> None:
    centers = np.array([[0.0, 0.0], [5.0, 5.0], [-5.0, 5.0]])
    x, y = make_blobs(centers, n_per_class=200, std=0.5, seed=0)
    assert x.shape == (600, 2) and y.shape == (600,)
    assert np.bincount(y).tolist() == [200, 200, 200]
    for k, c in enumerate(centers):
        np.testing.assert_allclose(x[y == k].mean(axis=0), c, atol=0.15)
    # Nearest-centre classification should be (almost) perfect: well separated.
    dists = np.linalg.norm(x[:, None, :] - centers[None], axis=-1)
    assert (dists.argmin(axis=1) == y).mean() > 0.99


# AI Example 069: Monte Carlo estimate of pi
def estimate_pi(n: int, seed: int) -> float:
    pts = np.random.default_rng(seed).random((n, 2))
    inside = (pts**2).sum(axis=1) <= 1.0  # quarter circle of radius 1
    return float(4.0 * inside.mean())


def test_069_monte_carlo_pi() -> None:
    est = estimate_pi(200_000, seed=0)
    # Standard error is about 4*sqrt(p(1-p)/n) ~ 0.004, so 0.02 is ~5 sigma.
    assert est == pytest.approx(np.pi, abs=0.02)
    assert estimate_pi(1000, seed=5) == estimate_pi(1000, seed=5)  # reproducible
    # Error shrinks roughly as 1/sqrt(n): average over seeds for stability.
    err_small = np.mean([abs(estimate_pi(100, s) - np.pi) for s in range(30)])
    err_large = np.mean([abs(estimate_pi(10_000, s) - np.pi) for s in range(30)])
    assert err_large < err_small


# AI Example 070: stdlib random.Random(seed) versus NumPy
def stdlib_sample(seed: int, n: int) -> list[float]:
    local = random.Random(seed)  # private instance, no global state touched
    return [local.random() for _ in range(n)]


def test_070_stdlib_random_vs_numpy() -> None:
    assert stdlib_sample(1, 5) == stdlib_sample(1, 5)
    assert stdlib_sample(1, 5) != stdlib_sample(2, 5)
    # Using global random.seed would leak between tests; instances do not.
    random.Random(99).random()
    assert stdlib_sample(1, 5) == stdlib_sample(1, 5)
    # Same seed, but different algorithms (Mersenne Twister vs PCG64):
    # sequences from the two libraries are NOT interchangeable.
    np_draws = np.random.default_rng(1).random(5).tolist()
    assert stdlib_sample(1, 5) != np_draws
    # Stdlib is fine for small Python-object tasks; NumPy for bulk arrays.
    items = ["a", "b", "c", "d"]
    shuffled = items.copy()
    random.Random(0).shuffle(shuffled)
    assert sorted(shuffled) == items

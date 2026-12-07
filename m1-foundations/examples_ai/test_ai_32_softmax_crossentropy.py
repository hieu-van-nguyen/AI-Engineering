"""Softmax, log-sum-exp and cross-entropy: the numerics behind classification losses.

AI Examples 311-320: naive vs stable softmax, log-sum-exp, log-softmax, cross-entropy
from logits, one-hot vs integer labels, temperature scaling, softmax gradient (p - y),
label smoothing, batch reduction (mean vs sum), entropy and KL divergence.

Run with: pytest m1-foundations/examples_ai/test_ai_32_softmax_crossentropy.py -q
"""

import math
from collections.abc import Callable

import numpy as np
import pytest
from numpy.typing import NDArray

type Array = NDArray[np.float64]


# AI Example 311: Naive softmax overflows on large logits; the stable version does not
def softmax_naive(z: Array) -> Array:
    e = np.exp(z)
    return e / e.sum()


def softmax_stable(z: Array) -> Array:
    e = np.exp(z - z.max())  # largest exponent becomes exp(0) = 1
    return e / e.sum()


def test_311_naive_softmax_overflow_vs_stable() -> None:
    z = np.array([1000.0, 1001.0, 1002.0])
    # exp(1000) is inf in float64; inf/inf is nan. Silence the warnings for the demo.
    with np.errstate(over="ignore", invalid="ignore"):
        naive = softmax_naive(z)
    assert np.all(np.isnan(naive))
    stable = softmax_stable(z)
    assert np.all(np.isfinite(stable))
    np.testing.assert_allclose(stable.sum(), 1.0)
    # Same as softmax([0, 1, 2]) because softmax is shift invariant
    np.testing.assert_allclose(stable, softmax_stable(np.array([0.0, 1.0, 2.0])))
    # With small logits both agree
    small = np.array([0.5, -1.0, 2.0])
    np.testing.assert_allclose(softmax_naive(small), softmax_stable(small))


# AI Example 312: The log-sum-exp trick
def logsumexp(z: Array, axis: int = -1) -> Array:
    """log(sum(exp(z))) = m + log(sum(exp(z - m))) with m = max(z)."""
    m = np.max(z, axis=axis, keepdims=True)
    out = m + np.log(np.sum(np.exp(z - m), axis=axis, keepdims=True))
    return np.squeeze(out, axis=axis)


def test_312_log_sum_exp_trick() -> None:
    z = np.array([[1.0, 2.0, 3.0], [-1.0, 0.0, 1.0]])
    expected = np.log(np.exp(z).sum(axis=1))
    np.testing.assert_allclose(logsumexp(z), expected)
    # Huge values: the trick still gives the right answer (max + log(count) when all equal)
    big = np.full(5, 1e4)
    assert float(logsumexp(big)) == pytest.approx(1e4 + math.log(5.0))
    # Extremely negative values do not underflow to log(0) = -inf
    tiny = np.array([-1e4, -1e4])
    assert float(logsumexp(tiny)) == pytest.approx(-1e4 + math.log(2.0))
    # Compare against NumPy's own implementation
    np.testing.assert_allclose(logsumexp(z), np.logaddexp.reduce(z, axis=1))


# AI Example 313: log-softmax computed directly from logits
def log_softmax(z: Array, axis: int = -1) -> Array:
    """z - logsumexp(z): never forms tiny probabilities, so log() never sees 0."""
    return z - np.expand_dims(logsumexp(z, axis=axis), axis=axis)


def test_313_log_softmax() -> None:
    z = np.array([[2.0, 1.0, 0.1], [0.0, 0.0, 0.0]])
    ls = log_softmax(z)
    np.testing.assert_allclose(np.exp(ls).sum(axis=1), np.ones(2))
    np.testing.assert_allclose(ls[1], np.full(3, -math.log(3.0)))
    # Direct log(softmax) underflows for extreme logits, log_softmax does not
    extreme = np.array([0.0, -2000.0])
    assert log_softmax(extreme)[1] == pytest.approx(-2000.0)
    with np.errstate(divide="ignore"):
        direct = np.log(softmax_stable(extreme))
    assert np.isneginf(direct[1])  # the naive route loses all information


# AI Example 314: Cross-entropy loss straight from logits
def cross_entropy_from_logits(logits: Array, labels: NDArray[np.int64]) -> Array:
    """Per-sample loss -log softmax(logits)[label]; what torch's CrossEntropyLoss computes."""
    ls = log_softmax(logits)
    return -ls[np.arange(len(labels)), labels]


def test_314_cross_entropy_from_logits() -> None:
    logits = np.array([[2.0, 0.0, 0.0], [0.0, 3.0, 0.0]])
    labels = np.array([0, 1])
    loss = cross_entropy_from_logits(logits, labels)
    expected = np.array([-math.log(math.exp(2) / (math.exp(2) + 2)), -math.log(math.exp(3) / (math.exp(3) + 2))])
    np.testing.assert_allclose(loss, expected)
    # Uniform logits over K classes give log(K) regardless of label (the "chance level" loss)
    uniform = cross_entropy_from_logits(np.zeros((3, 10)), np.array([0, 4, 9]))
    np.testing.assert_allclose(uniform, np.full(3, math.log(10.0)))
    # Wrong confident prediction is penalised heavily and stays finite
    wrong = cross_entropy_from_logits(np.array([[50.0, 0.0]]), np.array([1]))
    assert wrong[0] == pytest.approx(50.0, abs=1e-6)


# AI Example 315: One-hot labels and integer labels give identical loss
def cross_entropy_onehot(logits: Array, onehot: Array) -> Array:
    return -np.sum(onehot * log_softmax(logits), axis=-1)


def one_hot(labels: NDArray[np.int64], num_classes: int) -> Array:
    return np.eye(num_classes, dtype=np.float64)[labels]


def test_315_onehot_vs_integer_labels() -> None:
    rng = np.random.default_rng(315)
    logits = rng.normal(size=(6, 4))
    labels = rng.integers(0, 4, size=6)
    oh = one_hot(labels, 4)
    assert oh.shape == (6, 4)
    np.testing.assert_array_equal(oh.sum(axis=1), np.ones(6))
    np.testing.assert_allclose(cross_entropy_onehot(logits, oh), cross_entropy_from_logits(logits, labels))
    # Integer labels avoid materialising the (N, K) matrix: matters for vocab sizes of 50k+


# AI Example 316: Temperature scaling sharpens or flattens the distribution
def softmax_with_temperature(z: Array, temperature: float) -> Array:
    return softmax_stable(z / temperature)


def entropy(p: Array) -> float:
    nz = p[p > 0]
    return float(-np.sum(nz * np.log(nz)))


def test_316_temperature_scaling() -> None:
    z = np.array([2.0, 1.0, 0.0])
    cold = softmax_with_temperature(z, 0.1)
    base = softmax_with_temperature(z, 1.0)
    hot = softmax_with_temperature(z, 10.0)
    # Low temperature -> near argmax (greedy decoding); high -> near uniform (diverse sampling)
    assert cold[0] > 0.99
    assert np.abs(hot - 1.0 / 3.0).max() < 0.05
    assert entropy(cold) < entropy(base) < entropy(hot) <= math.log(3.0)
    # The ranking never changes with temperature
    for p in (cold, base, hot):
        np.testing.assert_array_equal(np.argsort(p), np.argsort(z))


# AI Example 317: Gradient of softmax cross-entropy w.r.t. logits is p - y
def ce_single(z: Array, label: int) -> float:
    return float(-log_softmax(z)[label])


def ce_grad(z: Array, label: int) -> Array:
    g = softmax_stable(z)
    g[label] -= 1.0  # p - onehot(label)
    return g


def numeric_grad(f: Callable[[Array], float], z: Array, h: float = 1e-6) -> Array:
    g = np.zeros_like(z)
    for i in range(z.size):
        zp, zm = z.copy(), z.copy()
        zp[i] += h
        zm[i] -= h
        g[i] = (f(zp) - f(zm)) / (2.0 * h)
    return g


def test_317_softmax_ce_gradient_is_p_minus_y() -> None:
    rng = np.random.default_rng(317)
    z = rng.normal(size=5)
    label = 3
    analytic = ce_grad(z, label)
    numeric = numeric_grad(lambda v: ce_single(v, label), z)
    np.testing.assert_allclose(analytic, numeric, rtol=1e-5, atol=1e-8)
    # Gradient components sum to zero: logits can be shifted freely
    assert analytic.sum() == pytest.approx(0.0, abs=1e-12)
    assert analytic[label] < 0.0  # the correct class's logit is pushed up


# AI Example 318: Label smoothing
def smooth_labels(labels: NDArray[np.int64], num_classes: int, eps: float) -> Array:
    """Target = (1 - eps) on the true class, eps/(K-1) spread over the rest."""
    k = num_classes
    out = np.full((len(labels), k), eps / (k - 1))
    out[np.arange(len(labels)), labels] = 1.0 - eps
    return out


def test_318_label_smoothing() -> None:
    labels = np.array([0, 2])
    t = smooth_labels(labels, 3, eps=0.1)
    np.testing.assert_allclose(t.sum(axis=1), np.ones(2))
    np.testing.assert_allclose(t[0], [0.9, 0.05, 0.05])
    # eps=0 recovers one-hot
    np.testing.assert_array_equal(smooth_labels(labels, 3, 0.0), one_hot(labels, 3))
    # Smoothed loss can't be driven to zero: an over-confident model is penalised
    confident = np.array([[20.0, 0.0, 0.0]])
    hard = cross_entropy_onehot(confident, one_hot(np.array([0]), 3))[0]
    soft = cross_entropy_onehot(confident, smooth_labels(np.array([0]), 3, 0.1))[0]
    assert hard < 1e-6
    assert soft > 1.0


# AI Example 319: Batch reduction, mean vs sum
def test_319_batch_cross_entropy_mean_vs_sum() -> None:
    rng = np.random.default_rng(319)
    logits = rng.normal(size=(8, 3))
    labels = rng.integers(0, 3, size=8)
    per_sample = cross_entropy_from_logits(logits, labels)
    assert per_sample.shape == (8,)
    assert per_sample.sum() == pytest.approx(8 * per_sample.mean())
    # Mean makes the loss (and gradient scale) independent of batch size, so the learning rate
    # does not need retuning when the batch grows. Duplicating the batch leaves the mean unchanged:
    doubled = cross_entropy_from_logits(np.vstack([logits, logits]), np.concatenate([labels, labels]))
    assert doubled.mean() == pytest.approx(per_sample.mean())
    assert doubled.sum() == pytest.approx(2 * per_sample.sum())


# AI Example 320: Entropy and KL divergence
def kl_divergence(p: Array, q: Array) -> float:
    """KL(p || q) = sum p log(p/q); terms with p = 0 contribute 0."""
    mask = p > 0
    return float(np.sum(p[mask] * np.log(p[mask] / q[mask])))


def test_320_entropy_and_kl_divergence() -> None:
    p = np.array([0.5, 0.25, 0.25])
    q = np.array([1 / 3, 1 / 3, 1 / 3])
    assert entropy(np.array([0.25] * 4)) == pytest.approx(math.log(4.0))  # uniform maximises entropy
    assert entropy(np.array([1.0, 0.0, 0.0])) == 0.0  # certainty has no entropy
    assert kl_divergence(p, p) == 0.0
    assert kl_divergence(p, q) > 0.0
    assert kl_divergence(p, q) != pytest.approx(kl_divergence(q, p))  # not symmetric
    # Cross-entropy decomposition: H(p, q) = H(p) + KL(p || q)
    cross = float(-np.sum(p * np.log(q)))
    assert cross == pytest.approx(entropy(p) + kl_divergence(p, q))
    # So minimising cross-entropy over q equals minimising KL, as H(p) is a constant

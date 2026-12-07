"""Activation functions and basic loss functions for neural networks.

AI Examples 301-310: sigmoid, tanh, ReLU, leaky ReLU, GELU (tanh approximation),
softplus, numerical derivative checks, softmax properties, regression losses
(MSE, MAE, Huber) and binary cross-entropy.

Run with: pytest m1-foundations/examples_ai/test_ai_31_activations_losses.py -q
"""

import math
from collections.abc import Callable

import numpy as np
import pytest
from numpy.typing import NDArray

type Array = NDArray[np.float64]
type ArrayFn = Callable[[Array], Array]


# AI Example 301: Numerically stable sigmoid (logistic) activation
def sigmoid(x: Array) -> Array:
    """1 / (1 + exp(-x)) computed without ever exponentiating a large positive number."""
    z = np.exp(-np.abs(x))  # always in (0, 1], so it can never overflow
    return np.where(x >= 0, 1.0 / (1.0 + z), z / (1.0 + z))


def test_301_sigmoid() -> None:
    x = np.array([-1000.0, -2.0, 0.0, 2.0, 1000.0])
    y = sigmoid(x)  # no overflow warning even at +-1000 (would fail under -W error)
    assert y[2] == 0.5
    assert y[0] == pytest.approx(0.0, abs=1e-300)
    assert y[-1] == 1.0
    # Symmetry: sigmoid(-x) = 1 - sigmoid(x); used to derive the binary-classifier logit
    np.testing.assert_allclose(sigmoid(-x), 1.0 - y, atol=1e-12)
    assert np.all((y >= 0.0) & (y <= 1.0))


# AI Example 302: tanh activation is zero-centred and bounded
def tanh(x: Array) -> Array:
    """Hyperbolic tangent; zero-centred output makes it nicer than sigmoid for hidden layers (RNNs)."""
    return np.tanh(x)


def test_302_tanh() -> None:
    x = np.linspace(-5.0, 5.0, 11)
    y = tanh(x)
    np.testing.assert_allclose(y, -tanh(-x), atol=1e-12)  # odd function
    assert np.all(np.abs(y) < 1.0)
    assert tanh(np.array([0.0]))[0] == 0.0
    # Relationship to sigmoid: tanh(x) = 2*sigmoid(2x) - 1
    np.testing.assert_allclose(y, 2.0 * sigmoid(2.0 * x) - 1.0, atol=1e-12)


# AI Example 303: ReLU, the default hidden activation of modern deep nets
def relu(x: Array) -> Array:
    """max(0, x) element-wise."""
    return np.maximum(0.0, x)


def test_303_relu() -> None:
    x = np.array([-3.0, -0.5, 0.0, 0.5, 3.0])
    np.testing.assert_array_equal(relu(x), [0.0, 0.0, 0.0, 0.5, 3.0])
    # ReLU is idempotent: applying it twice changes nothing
    np.testing.assert_array_equal(relu(relu(x)), relu(x))
    # Positive homogeneity: relu(a*x) = a*relu(x) for a > 0 (why scale tricks work across layers)
    np.testing.assert_allclose(relu(4.0 * x), 4.0 * relu(x))


# AI Example 304: Leaky ReLU avoids "dead" neurons
def leaky_relu(x: Array, slope: float = 0.01) -> Array:
    """x for x > 0, slope * x otherwise; negative inputs still carry a small gradient."""
    return np.where(x > 0, x, slope * x)


def test_304_leaky_relu() -> None:
    x = np.array([-10.0, -1.0, 0.0, 2.0])
    np.testing.assert_allclose(leaky_relu(x), [-0.1, -0.01, 0.0, 2.0])
    np.testing.assert_allclose(leaky_relu(x, slope=0.2), [-2.0, -0.2, 0.0, 2.0])
    # slope=0 degenerates to plain ReLU
    np.testing.assert_array_equal(leaky_relu(x, slope=0.0), relu(x))


# AI Example 305: GELU tanh approximation vs the exact erf definition
def gelu(x: Array) -> Array:
    """GELU as used in BERT/GPT: 0.5*x*(1 + tanh(sqrt(2/pi)*(x + 0.044715 x^3)))."""
    inner = math.sqrt(2.0 / math.pi) * (x + 0.044715 * x**3)
    return 0.5 * x * (1.0 + np.tanh(inner))


def gelu_exact(x: Array) -> Array:
    """Exact GELU: x * Phi(x) where Phi is the standard normal CDF."""
    cdf = np.array([0.5 * (1.0 + math.erf(float(v) / math.sqrt(2.0))) for v in x])
    return x * cdf


def test_305_gelu_approximation() -> None:
    x = np.linspace(-6.0, 6.0, 121)
    # The tanh approximation is within ~5e-4 of the exact form everywhere
    np.testing.assert_allclose(gelu(x), gelu_exact(x), atol=1e-3)
    assert gelu(np.array([0.0]))[0] == 0.0
    # Unlike ReLU, GELU is smooth and slightly negative for small negative inputs
    assert gelu(np.array([-0.5]))[0] < 0.0
    np.testing.assert_allclose(gelu(np.array([10.0])), [10.0], atol=1e-6)


# AI Example 306: Softplus, a smooth ReLU
def softplus(x: Array) -> Array:
    """log(1 + exp(x)) computed stably via logaddexp."""
    return np.logaddexp(0.0, x)


def test_306_softplus() -> None:
    x = np.array([-50.0, -1.0, 0.0, 1.0, 50.0, 800.0])
    y = softplus(x)  # 800 would overflow exp(), logaddexp handles it
    assert y[2] == pytest.approx(math.log(2.0))
    assert np.all(y > 0.0)  # strictly positive, e.g. for predicting a std-dev
    np.testing.assert_allclose(y[-2:], [50.0, 800.0])  # ~identity for large x
    # Softplus upper-bounds ReLU, differing by at most log(2)
    grid = np.linspace(-10.0, 10.0, 41)
    gap = softplus(grid) - relu(grid)
    assert np.all(gap >= 0.0) and gap.max() == pytest.approx(math.log(2.0))


# AI Example 307: Check each activation's derivative against finite differences
def d_sigmoid(x: Array) -> Array:
    s = sigmoid(x)
    return s * (1.0 - s)


def d_tanh(x: Array) -> Array:
    return 1.0 - np.tanh(x) ** 2


def d_relu(x: Array) -> Array:
    return (x > 0).astype(np.float64)


def d_leaky_relu(x: Array) -> Array:
    return np.where(x > 0, 1.0, 0.01)


def d_gelu(x: Array) -> Array:
    c = math.sqrt(2.0 / math.pi)
    t = np.tanh(c * (x + 0.044715 * x**3))
    return 0.5 * (1.0 + t) + 0.5 * x * (1.0 - t**2) * c * (1.0 + 3 * 0.044715 * x**2)


def d_softplus(x: Array) -> Array:
    return sigmoid(x)  # derivative of softplus is exactly the sigmoid


def numerical_derivative(f: ArrayFn, x: Array, h: float = 1e-5) -> Array:
    """Central difference (f(x+h) - f(x-h)) / 2h; the standard 'gradient check' building block."""
    return (f(x + h) - f(x - h)) / (2.0 * h)


@pytest.mark.parametrize(
    ("fn", "dfn"),
    [
        (sigmoid, d_sigmoid),
        (tanh, d_tanh),
        (relu, d_relu),
        (leaky_relu, d_leaky_relu),
        (gelu, d_gelu),
        (softplus, d_softplus),
    ],
    ids=["sigmoid", "tanh", "relu", "leaky_relu", "gelu", "softplus"],
)
def test_307_derivatives_match_numerical(fn: ArrayFn, dfn: ArrayFn) -> None:
    # Stay away from 0 where ReLU-family functions have a kink
    x = np.array([-3.0, -1.2, -0.3, 0.4, 1.5, 3.0])
    np.testing.assert_allclose(dfn(x), numerical_derivative(fn, x), rtol=1e-5, atol=1e-7)


# AI Example 308: Softmax turns logits into a probability distribution
def softmax(z: Array, axis: int = -1) -> Array:
    """Stable softmax: subtracting the max does not change the result but prevents overflow."""
    shifted = z - np.max(z, axis=axis, keepdims=True)
    e = np.exp(shifted)
    return e / np.sum(e, axis=axis, keepdims=True)


def test_308_softmax_properties() -> None:
    rng = np.random.default_rng(308)
    z = rng.normal(size=(4, 5))
    p = softmax(z)
    np.testing.assert_allclose(p.sum(axis=-1), np.ones(4))  # rows sum to 1
    assert np.all(p > 0.0)
    # Shift invariance: adding a constant to every logit changes nothing
    np.testing.assert_allclose(softmax(z + 123.0), p)
    # Order preserving: the largest logit gets the largest probability
    np.testing.assert_array_equal(p.argmax(axis=-1), z.argmax(axis=-1))
    # Equal logits give a uniform distribution
    np.testing.assert_allclose(softmax(np.zeros(4)), np.full(4, 0.25))


# AI Example 309: Regression losses MSE, MAE and Huber
def mse(y_true: Array, y_pred: Array) -> float:
    return float(np.mean((y_pred - y_true) ** 2))


def mae(y_true: Array, y_pred: Array) -> float:
    return float(np.mean(np.abs(y_pred - y_true)))


def huber(y_true: Array, y_pred: Array, delta: float = 1.0) -> float:
    """Quadratic near zero, linear in the tails: robust to outliers but still smooth."""
    err = np.abs(y_pred - y_true)
    quad = 0.5 * err**2
    lin = delta * (err - 0.5 * delta)
    return float(np.mean(np.where(err <= delta, quad, lin)))


def test_309_mse_mae_huber() -> None:
    y = np.array([1.0, 2.0, 3.0, 4.0])
    clean = np.array([1.5, 2.0, 2.5, 4.0])  # errors: 0.5, 0, 0.5, 0
    assert mse(y, clean) == pytest.approx(0.125)
    assert mae(y, clean) == pytest.approx(0.25)
    assert huber(y, clean) == pytest.approx(0.0625)  # all errors <= delta -> 0.5 * MSE
    assert mse(y, y) == mae(y, y) == huber(y, y) == 0.0
    # One outlier: MSE explodes, Huber grows only linearly
    outlier = np.array([1.0, 2.0, 3.0, 14.0])  # error of 10 on one sample
    assert mse(y, outlier) == pytest.approx(25.0)
    assert mae(y, outlier) == pytest.approx(2.5)
    assert huber(y, outlier) == pytest.approx((1.0 * (10.0 - 0.5)) / 4.0)
    assert huber(y, outlier) < mae(y, outlier) < mse(y, outlier)


# AI Example 310: Binary cross-entropy for probabilistic classifiers
def binary_cross_entropy(y: Array, p: Array, eps: float = 1e-12) -> float:
    """-mean(y log p + (1-y) log(1-p)), with clipping so log(0) never happens."""
    p = np.clip(p, eps, 1.0 - eps)
    return float(-np.mean(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))


def test_310_binary_cross_entropy() -> None:
    y = np.array([1.0, 0.0, 1.0, 0.0])
    # Maximum-uncertainty predictions cost log(2) per sample
    assert binary_cross_entropy(y, np.full(4, 0.5)) == pytest.approx(math.log(2.0))
    # Confident and right -> near zero; confident and wrong -> large
    good = binary_cross_entropy(y, np.array([0.99, 0.01, 0.99, 0.01]))
    bad = binary_cross_entropy(y, np.array([0.01, 0.99, 0.01, 0.99]))
    assert good == pytest.approx(-math.log(0.99))
    assert bad == pytest.approx(-math.log(0.01))
    assert good < math.log(2.0) < bad
    # Clipping keeps a hard 0/1 mistake finite instead of inf
    hard_wrong = binary_cross_entropy(np.array([1.0]), np.array([0.0]))
    assert math.isfinite(hard_wrong) and hard_wrong > 25.0

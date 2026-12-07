"""Logistic regression from scratch: sigmoid, log-loss, training, thresholds, L2, one-vs-rest, softmax.

AI Examples 241-250.

Run with: pytest m1-foundations/examples_ai/test_ai_25_logistic_regression.py -q
"""

import numpy as np
import pytest
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]


# AI Example 241: Numerically stable sigmoid (no overflow warnings)
def sigmoid(z: FloatArray) -> FloatArray:
    """Evaluate exp only on non-positive arguments so it can never overflow."""
    out = np.empty_like(z, dtype=np.float64)
    pos = z >= 0
    out[pos] = 1.0 / (1.0 + np.exp(-z[pos]))
    ez = np.exp(z[~pos])  # z < 0 here, so ez is in (0, 1)
    out[~pos] = ez / (1.0 + ez)
    return out


def naive_sigmoid(z: FloatArray) -> FloatArray:
    return 1.0 / (1.0 + np.exp(-z))


def test_241_stable_sigmoid_no_overflow() -> None:
    z = np.array([-1000.0, -50.0, 0.0, 50.0, 1000.0])
    # The naive formula overflows in exp(1000) and emits a RuntimeWarning
    with pytest.warns(RuntimeWarning, match="overflow"):
        naive_sigmoid(z)
    out = sigmoid(z)  # completes silently, even under -W error
    np.testing.assert_allclose(out, [0.0, 1.9287498479639315e-22, 0.5, 1.0, 1.0], atol=1e-15)
    # Symmetry: sigmoid(-z) = 1 - sigmoid(z)
    zz = np.linspace(-10, 10, 21)
    np.testing.assert_allclose(sigmoid(-zz), 1.0 - sigmoid(zz), atol=1e-15)


# AI Example 242: Log-loss (binary cross-entropy) with clipping
def log_loss(y: FloatArray, p: FloatArray, eps: float = 1e-12) -> float:
    """-mean(y log p + (1-y) log(1-p)); clip p so log(0) never happens."""
    p = np.clip(p, eps, 1.0 - eps)
    return float(-np.mean(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))


def test_242_log_loss_with_clipping() -> None:
    y = np.array([1.0, 0.0, 1.0, 0.0])
    confident_right = np.array([0.99, 0.01, 0.99, 0.01])
    uncertain = np.full(4, 0.5)
    assert log_loss(y, confident_right) < log_loss(y, uncertain)
    assert log_loss(y, uncertain) == pytest.approx(np.log(2.0))  # 0.693 = chance level
    # Confidently wrong predictions of exactly 0/1 would be inf/nan without clipping
    confident_wrong = np.array([0.0, 1.0, 0.0, 1.0])
    loss = log_loss(y, confident_wrong)
    assert np.isfinite(loss)
    assert loss == pytest.approx(-np.log(1e-12))  # large but finite (about 27.6)


# AI Example 243: Gradient of log-loss
def log_loss_grad(x: FloatArray, y: FloatArray, w: FloatArray) -> FloatArray:
    """For p = sigmoid(Xw): dL/dw = X^T (p - y) / n. The sigmoid derivative cancels out."""
    p = sigmoid(x @ w)
    return x.T @ (p - y) / len(y)


def test_243_log_loss_gradient_matches_numeric() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(size=(30, 3))
    y = (rng.random(30) > 0.5).astype(np.float64)
    w = rng.normal(size=3)
    analytic = log_loss_grad(x, y, w)
    eps = 1e-6
    numeric = np.zeros(3)
    for i in range(3):
        e = np.zeros(3)
        e[i] = eps
        numeric[i] = (log_loss(y, sigmoid(x @ (w + e))) - log_loss(y, sigmoid(x @ (w - e)))) / (
            2 * eps
        )
    np.testing.assert_allclose(analytic, numeric, rtol=1e-5, atol=1e-8)


# Shared helpers for the examples below
def make_blobs(
    centers: FloatArray, n_per_class: int, std: float, seed: int
) -> tuple[FloatArray, IntArray]:
    """Gaussian clusters, one per center; label i belongs to centers[i]."""
    rng = np.random.default_rng(seed)
    x = np.vstack([rng.normal(c, std, size=(n_per_class, len(c))) for c in centers])
    y = np.repeat(np.arange(len(centers)), n_per_class).astype(np.int64)
    return x, y


def add_bias(x: FloatArray) -> FloatArray:
    return np.hstack([np.ones((len(x), 1)), x])


# AI Example 244: Training loop on linearly separable blobs
def train_logistic(
    x: FloatArray, y: FloatArray, lr: float = 0.5, steps: int = 300, l2: float = 0.0
) -> FloatArray:
    """Gradient descent on log-loss. The first weight is the bias and is not regularised."""
    xb = add_bias(x)
    w = np.zeros(xb.shape[1])
    for _ in range(steps):
        grad = log_loss_grad(xb, y, w)
        grad[1:] += l2 * w[1:]
        w = w - lr * grad
    return w


def predict_proba(x: FloatArray, w: FloatArray) -> FloatArray:
    return sigmoid(add_bias(x) @ w)


def test_244_training_reaches_high_accuracy() -> None:
    x, y = make_blobs(np.array([[-2.0, -2.0], [2.0, 2.0]]), n_per_class=50, std=1.0, seed=0)
    w = train_logistic(x, y.astype(np.float64))
    preds = (predict_proba(x, w) >= 0.5).astype(np.int64)
    assert float(np.mean(preds == y)) >= 0.95
    # Training should beat the initial all-zero model (chance-level log-loss ln 2)
    assert log_loss(y.astype(np.float64), predict_proba(x, w)) < 0.3


# AI Example 245: Decision boundary check
def test_245_decision_boundary_is_where_logit_is_zero() -> None:
    w = np.array([-3.0, 1.0, 1.0])  # bias, w1, w2: boundary is x1 + x2 = 3
    on_boundary = np.array([[1.0, 2.0], [3.0, 0.0], [-1.0, 4.0]])
    np.testing.assert_allclose(predict_proba(on_boundary, w), 0.5)
    above = np.array([[3.0, 3.0]])
    below = np.array([[0.0, 0.0]])
    assert predict_proba(above, w)[0] > 0.5 > predict_proba(below, w)[0]
    # The weight vector is normal to the boundary: moving along it never changes p
    direction = np.array([1.0, -1.0])
    assert direction @ w[1:] == 0.0
    moved = on_boundary + 5.0 * direction
    np.testing.assert_allclose(predict_proba(moved, w), 0.5)


# AI Example 246: predict_proba stays within [0, 1]
def test_246_predict_proba_in_unit_interval() -> None:
    rng = np.random.default_rng(1)
    x = rng.normal(scale=1000.0, size=(200, 3))  # huge inputs -> huge logits
    w = rng.normal(scale=10.0, size=4)
    p = predict_proba(x, w)
    assert p.shape == (200,)
    assert np.all(np.isfinite(p))
    assert np.all((p >= 0.0) & (p <= 1.0))


# AI Example 247: Threshold choice trades precision against recall
def precision_recall(y: IntArray, p: FloatArray, threshold: float) -> tuple[float, float]:
    pred = p >= threshold
    tp = int(np.sum(pred & (y == 1)))
    fp = int(np.sum(pred & (y == 0)))
    fn = int(np.sum(~pred & (y == 1)))
    precision = tp / (tp + fp) if tp + fp else 1.0  # convention: no predictions, no errors
    recall = tp / (tp + fn) if tp + fn else 0.0
    return precision, recall


def test_247_threshold_trades_precision_for_recall() -> None:
    # Overlapping clusters, so no threshold is perfect
    x, y = make_blobs(np.array([[-1.0, -1.0], [1.0, 1.0]]), n_per_class=100, std=1.2, seed=2)
    w = train_logistic(x, y.astype(np.float64))
    p = predict_proba(x, w)
    thresholds = [0.1, 0.3, 0.5, 0.7, 0.9]
    recalls = [precision_recall(y, p, t)[1] for t in thresholds]
    n_positive_preds = [int(np.sum(p >= t)) for t in thresholds]
    # Raising the threshold can only remove positive predictions, never add them
    assert recalls == sorted(recalls, reverse=True)
    assert n_positive_preds == sorted(n_positive_preds, reverse=True)
    # A strict threshold is more precise than a lenient one on this overlapping data
    assert precision_recall(y, p, 0.9)[0] > precision_recall(y, p, 0.1)[0]
    assert recalls[0] > recalls[-1]


# AI Example 248: L2 regularisation shrinks the weights
def test_248_l2_regularisation_shrinks_weights() -> None:
    x, y = make_blobs(np.array([[-2.0, -2.0], [2.0, 2.0]]), n_per_class=40, std=1.0, seed=3)
    yf = y.astype(np.float64)
    norms = [
        float(np.linalg.norm(train_logistic(x, yf, steps=500, l2=lam)[1:]))
        for lam in (0.0, 0.01, 0.1, 1.0)
    ]
    # Separable-ish data lets the unregularised weights keep growing; L2 holds them back
    assert norms == sorted(norms, reverse=True)
    assert norms[-1] < 0.5 * norms[0]
    # Regularised model still classifies well
    w = train_logistic(x, yf, steps=500, l2=0.1)
    assert float(np.mean((predict_proba(x, w) >= 0.5) == y)) >= 0.95


# AI Example 249: Multiclass via one-vs-rest on 3 blobs
def fit_one_vs_rest(x: FloatArray, y: IntArray, n_classes: int) -> FloatArray:
    """Train one binary classifier per class (class k vs. everything else)."""
    return np.stack([train_logistic(x, (y == k).astype(np.float64)) for k in range(n_classes)])


def predict_one_vs_rest(x: FloatArray, weights: FloatArray) -> IntArray:
    scores = np.stack([predict_proba(x, w) for w in weights], axis=1)  # (n, K)
    return np.argmax(scores, axis=1).astype(np.int64)


def test_249_one_vs_rest_three_blobs() -> None:
    centers = np.array([[0.0, 4.0], [-4.0, -2.0], [4.0, -2.0]])
    x, y = make_blobs(centers, n_per_class=40, std=0.8, seed=4)
    weights = fit_one_vs_rest(x, y, n_classes=3)
    assert weights.shape == (3, 3)  # (classes, bias + 2 features)
    preds = predict_one_vs_rest(x, weights)
    assert float(np.mean(preds == y)) >= 0.95
    # Each blob center is assigned to its own class
    np.testing.assert_array_equal(predict_one_vs_rest(centers, weights), [0, 1, 2])


# AI Example 250: Softmax regression gradient check
def softmax(logits: FloatArray) -> FloatArray:
    """Row-wise softmax; subtracting the row max keeps exp() from overflowing."""
    shifted = logits - logits.max(axis=1, keepdims=True)
    e = np.exp(shifted)
    return e / e.sum(axis=1, keepdims=True)


def softmax_ce_loss(x: FloatArray, y: IntArray, w: FloatArray) -> float:
    p = softmax(x @ w)
    return float(-np.mean(np.log(p[np.arange(len(y)), y])))


def softmax_ce_grad(x: FloatArray, y: IntArray, w: FloatArray) -> FloatArray:
    """dL/dW = X^T (P - Y_onehot) / n: same form as binary logistic regression."""
    p = softmax(x @ w)
    p[np.arange(len(y)), y] -= 1.0
    return x.T @ p / len(y)


def test_250_softmax_regression_gradient_check() -> None:
    rng = np.random.default_rng(5)
    x = rng.normal(size=(12, 4))
    y = rng.integers(0, 3, size=12).astype(np.int64)
    w = rng.normal(scale=0.5, size=(4, 3))
    # Softmax rows are valid distributions, even for extreme logits
    probs = softmax(np.array([[1000.0, 0.0, -1000.0], [1.0, 2.0, 3.0]]))
    np.testing.assert_allclose(probs.sum(axis=1), 1.0)
    np.testing.assert_allclose(probs[0], [1.0, 0.0, 0.0], atol=1e-12)
    analytic = softmax_ce_grad(x, y, w)
    numeric = np.zeros_like(w)
    eps = 1e-6
    for idx in np.ndindex(*w.shape):
        e = np.zeros_like(w)
        e[idx] = eps
        numeric[idx] = (softmax_ce_loss(x, y, w + e) - softmax_ce_loss(x, y, w - e)) / (2 * eps)
    np.testing.assert_allclose(analytic, numeric, rtol=1e-5, atol=1e-8)
    assert analytic.shape == w.shape

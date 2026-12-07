"""Gradient descent: step sizes, MSE gradients, batch/mini-batch/momentum, schedules, gradient checks.

AI Examples 231-240.

Run with: pytest m1-foundations/examples_ai/test_ai_24_gradient_descent.py -q
"""

import math
from collections.abc import Callable

import numpy as np
import pytest
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


# AI Example 231: 1-D function minimisation
def gradient_descent_1d(
    grad: Callable[[float], float], x0: float, lr: float, steps: int
) -> float:
    """Repeat x <- x - lr * f'(x) for a fixed number of steps."""
    x = x0
    for _ in range(steps):
        x -= lr * grad(x)
    return x


def test_231_minimise_1d_quadratic() -> None:
    # f(x) = (x - 3)^2 has f'(x) = 2(x - 3) and its minimum at x = 3
    x_min = gradient_descent_1d(lambda x: 2.0 * (x - 3.0), x0=-10.0, lr=0.1, steps=200)
    assert x_min == pytest.approx(3.0, abs=1e-9)
    # Each step shrinks the distance to the minimum by exactly (1 - 2*lr) = 0.8
    one_step = gradient_descent_1d(lambda x: 2.0 * (x - 3.0), x0=-10.0, lr=0.1, steps=1)
    assert abs(one_step - 3.0) == pytest.approx(0.8 * 13.0)


# AI Example 232: Learning rate too small / too large
def test_232_learning_rate_small_vs_large() -> None:
    grad = lambda x: 2.0 * x  # f(x) = x^2, minimum at 0  # noqa: E731
    start = 5.0
    tiny = gradient_descent_1d(grad, start, lr=0.001, steps=20)
    good = gradient_descent_1d(grad, start, lr=0.1, steps=20)
    huge = gradient_descent_1d(grad, start, lr=1.1, steps=20)
    # Too small: barely moved. Good: close to 0. Too large: each step overshoots by
    # more than it corrects (|1 - 2*1.1| = 1.2 > 1), so the iterate diverges.
    assert 4.5 < tiny < start
    assert abs(good) < 0.1
    assert abs(huge) > abs(start)
    assert abs(huge) == pytest.approx(start * 1.2**20)
    assert math.isfinite(huge)  # still finite after 20 steps: no overflow warning


# Shared helpers for the examples that follow
def mse_loss(x: FloatArray, y: FloatArray, w: FloatArray) -> float:
    r = x @ w - y
    return float(np.mean(r**2))


# AI Example 233: Gradient of MSE derived and checked numerically
def mse_grad(x: FloatArray, y: FloatArray, w: FloatArray) -> FloatArray:
    """L = mean((Xw - y)^2)  =>  dL/dw = (2/n) X^T (Xw - y)."""
    return (2.0 / len(y)) * x.T @ (x @ w - y)


def test_233_mse_gradient_matches_finite_differences() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(size=(20, 3))
    y = rng.normal(size=20)
    w = rng.normal(size=3)
    analytic = mse_grad(x, y, w)
    eps = 1e-6
    numeric = np.zeros_like(w)
    for i in range(len(w)):
        step = np.zeros_like(w)
        step[i] = eps
        # Central difference has O(eps^2) error, far better than a forward difference
        numeric[i] = (mse_loss(x, y, w + step) - mse_loss(x, y, w - step)) / (2 * eps)
    np.testing.assert_allclose(analytic, numeric, rtol=1e-6, atol=1e-8)
    assert analytic.shape == w.shape


# AI Example 234: Batch GD converges to the closed-form solution
def batch_gd(
    x: FloatArray, y: FloatArray, lr: float, steps: int
) -> tuple[FloatArray, list[float]]:
    w = np.zeros(x.shape[1])
    losses = [mse_loss(x, y, w)]
    for _ in range(steps):
        w = w - lr * mse_grad(x, y, w)
        losses.append(mse_loss(x, y, w))
    return w, losses


def test_234_batch_gd_matches_closed_form() -> None:
    rng = np.random.default_rng(1)
    x = np.hstack([np.ones((100, 1)), rng.normal(size=(100, 2))])
    y = x @ np.array([1.0, 2.0, -3.0]) + rng.normal(scale=0.3, size=100)
    w_gd, losses = batch_gd(x, y, lr=0.1, steps=1000)
    w_closed = np.linalg.lstsq(x, y, rcond=None)[0]
    np.testing.assert_allclose(w_gd, w_closed, atol=1e-6)
    assert losses[-1] < losses[0]
    assert len(losses) == 1001  # initial loss plus one per step


# AI Example 235: Stochastic and mini-batch GD with seeded shuffling
def minibatch_gd(
    x: FloatArray, y: FloatArray, lr: float, epochs: int, batch_size: int, seed: int
) -> FloatArray:
    """batch_size=1 is SGD, batch_size=n is full-batch GD. Data is reshuffled each epoch."""
    rng = np.random.default_rng(seed)
    w = np.zeros(x.shape[1])
    n = len(y)
    for _ in range(epochs):
        order = rng.permutation(n)
        for start in range(0, n, batch_size):
            idx = order[start : start + batch_size]
            w = w - lr * mse_grad(x[idx], y[idx], w)
    return w


def test_235_sgd_and_minibatch_with_seeded_shuffling() -> None:
    rng = np.random.default_rng(2)
    x = np.hstack([np.ones((64, 1)), rng.normal(size=(64, 2))])
    true_w = np.array([0.5, 1.5, -2.0])
    y = x @ true_w  # noiseless, so even SGD with a constant rate converges
    for batch_size in (1, 8, 64):
        w = minibatch_gd(x, y, lr=0.05, epochs=300, batch_size=batch_size, seed=0)
        np.testing.assert_allclose(w, true_w, atol=1e-3)
    # Seeded shuffling makes the stochastic path exactly reproducible
    a = minibatch_gd(x, y, lr=0.05, epochs=2, batch_size=8, seed=7)
    b = minibatch_gd(x, y, lr=0.05, epochs=2, batch_size=8, seed=7)
    c = minibatch_gd(x, y, lr=0.05, epochs=2, batch_size=8, seed=8)
    np.testing.assert_array_equal(a, b)
    assert not np.array_equal(a, c)


# AI Example 236: Momentum
def descend_quadratic(
    scales: FloatArray, lr: float, momentum: float, steps: int
) -> float:
    """Minimise f(p) = 0.5 * sum(scales * p^2) from p = 1, return the final loss."""
    p = np.ones_like(scales)
    velocity = np.zeros_like(p)
    for _ in range(steps):
        grad = scales * p
        velocity = momentum * velocity - lr * grad  # velocity accumulates past gradients
        p = p + velocity
    return float(0.5 * np.sum(scales * p**2))


def test_236_momentum_speeds_up_ill_conditioned_problem() -> None:
    # Curvatures 1 and 50: a very elongated valley, typical of badly scaled features
    scales = np.array([1.0, 50.0])
    plain = descend_quadratic(scales, lr=0.03, momentum=0.0, steps=100)
    with_momentum = descend_quadratic(scales, lr=0.03, momentum=0.8, steps=100)
    # Plain GD crawls along the shallow direction (factor 0.97 per step);
    # momentum builds up speed there. Too much (0.9+) would oscillate in the steep one.
    assert with_momentum < plain
    assert with_momentum < 1e-3 * plain
    # momentum=0 reduces to ordinary gradient descent
    assert descend_quadratic(scales, 0.03, 0.0, 0) == pytest.approx(0.5 * 51.0)


# AI Example 237: Learning rate decay schedules
def step_decay(lr0: float, epoch: int, drop: float = 0.5, every: int = 10) -> float:
    return lr0 * drop ** (epoch // every)


def exponential_decay(lr0: float, epoch: int, gamma: float = 0.9) -> float:
    return lr0 * gamma**epoch


def cosine_decay(lr0: float, epoch: int, total: int) -> float:
    return 0.5 * lr0 * (1.0 + math.cos(math.pi * epoch / total))


def test_237_learning_rate_schedules() -> None:
    lr0 = 0.1
    assert step_decay(lr0, 0) == lr0
    assert step_decay(lr0, 9) == lr0  # constant inside a step
    assert step_decay(lr0, 10) == pytest.approx(0.05)
    assert step_decay(lr0, 25) == pytest.approx(0.025)
    assert exponential_decay(lr0, 2) == pytest.approx(0.081)
    assert cosine_decay(lr0, 0, 100) == pytest.approx(lr0)
    assert cosine_decay(lr0, 50, 100) == pytest.approx(0.05)
    assert cosine_decay(lr0, 100, 100) == pytest.approx(0.0, abs=1e-15)
    for schedule in (
        lambda e: step_decay(lr0, e),
        lambda e: exponential_decay(lr0, e),
        lambda e: cosine_decay(lr0, e, 100),
    ):
        values = [schedule(e) for e in range(101)]
        assert all(a >= b for a, b in zip(values, values[1:], strict=False))  # never grows


# AI Example 238: Convergence stopping criterion with tolerance
def gd_until_converged(
    x: FloatArray, y: FloatArray, lr: float, tol: float, max_iter: int
) -> tuple[FloatArray, int]:
    """Stop when the gradient norm drops below tol, or after max_iter steps."""
    w = np.zeros(x.shape[1])
    for i in range(max_iter):
        g = mse_grad(x, y, w)
        if np.linalg.norm(g) < tol:
            return w, i
        w = w - lr * g
    return w, max_iter


def test_238_stopping_criterion_with_tolerance() -> None:
    rng = np.random.default_rng(3)
    x = rng.normal(size=(50, 2))
    y = x @ np.array([2.0, -1.0])
    w_loose, n_loose = gd_until_converged(x, y, lr=0.1, tol=1e-2, max_iter=5000)
    w_tight, n_tight = gd_until_converged(x, y, lr=0.1, tol=1e-8, max_iter=5000)
    assert n_loose < n_tight < 5000  # tighter tolerance needs more steps, both stop early
    assert np.linalg.norm(mse_grad(x, y, w_tight)) < 1e-8
    assert np.linalg.norm(w_tight - np.array([2.0, -1.0])) < np.linalg.norm(
        w_loose - np.array([2.0, -1.0])
    )
    # The cap guards against a rate that is far too small ever reaching the tolerance
    _, n_capped = gd_until_converged(x, y, lr=1e-6, tol=1e-8, max_iter=50)
    assert n_capped == 50


# AI Example 239: Loss decreases monotonically on a convex problem
def test_239_loss_monotonically_decreases_when_convex() -> None:
    rng = np.random.default_rng(4)
    x = rng.normal(size=(80, 3))
    y = x @ np.array([1.0, -2.0, 0.5]) + rng.normal(scale=0.2, size=80)
    # MSE is convex; with lr < 1/L (L = largest eigenvalue of the Hessian 2 X^T X / n)
    # every step is guaranteed to reduce the loss.
    lipschitz = float(np.linalg.eigvalsh(2.0 * x.T @ x / len(y)).max())
    _, losses = batch_gd(x, y, lr=1.0 / lipschitz, steps=100)
    diffs = np.diff(losses)
    assert np.all(diffs <= 1e-15)
    assert losses[-1] < 0.5 * losses[0]
    # With lr > 2/L the iteration diverges instead and the loss increases
    _, bad_losses = batch_gd(x, y, lr=2.5 / lipschitz, steps=20)
    assert bad_losses[-1] > bad_losses[0]


# AI Example 240: Numerical gradient checker
def gradient_check(
    f: Callable[[FloatArray], float],
    grad_f: Callable[[FloatArray], FloatArray],
    x: FloatArray,
    eps: float = 1e-6,
) -> float:
    """Max relative error between analytic and central-difference gradients."""
    analytic = grad_f(x)
    numeric = np.zeros_like(x)
    for i in range(x.size):
        step = np.zeros_like(x)
        step.flat[i] = eps
        numeric.flat[i] = (f(x + step) - f(x - step)) / (2 * eps)
    denom = np.maximum(np.abs(analytic) + np.abs(numeric), 1e-12)
    return float(np.max(np.abs(analytic - numeric) / denom))


def test_240_gradient_checker_detects_bugs() -> None:
    def f(v: FloatArray) -> float:
        return float(np.sum(v**3) + np.sum(np.sin(v)))

    def good_grad(v: FloatArray) -> FloatArray:
        return 3 * v**2 + np.cos(v)

    def bad_grad(v: FloatArray) -> FloatArray:
        return 3 * v**2 - np.cos(v)  # sign bug, the classic backprop mistake

    point = np.array([0.3, -1.2, 2.0])
    assert gradient_check(f, good_grad, point) < 1e-6
    assert gradient_check(f, bad_grad, point) > 1e-2

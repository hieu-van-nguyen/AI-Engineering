"""Gradient-based optimizers and training utilities.

AI Examples 341-350: SGD, momentum, Nesterov, RMSProp, Adam with bias correction,
comparison on a 2-D quadratic bowl, weight decay (L2 vs decoupled), gradient clipping,
learning-rate schedules (step, cosine, warmup) and a hand-checked Adam first step.

Every optimizer exposes `step(params, grads) -> new_params` and keeps its own state.

Run with: pytest m1-foundations/examples_ai/test_ai_35_optimizers.py -q
"""

import math
from typing import Protocol

import numpy as np
import pytest
from numpy.typing import NDArray

type Array = NDArray[np.float64]


class Optimizer(Protocol):
    def step(self, params: Array, grads: Array) -> Array: ...


# AI Example 341: Plain stochastic gradient descent
class SGD:
    def __init__(self, lr: float) -> None:
        self.lr = lr

    def step(self, params: Array, grads: Array) -> Array:
        return params - self.lr * grads  # walk downhill proportional to the gradient


def test_341_sgd() -> None:
    opt = SGD(lr=0.1)
    np.testing.assert_allclose(opt.step(np.array([1.0, -2.0]), np.array([0.5, 0.5])), [0.95, -2.05])
    # Minimise f(x) = x^2 (gradient 2x): each step multiplies x by (1 - 2*lr)
    x = np.array([4.0])
    for _ in range(10):
        x = opt.step(x, 2.0 * x)
    np.testing.assert_allclose(x, 4.0 * 0.8**10)
    # Too large a learning rate overshoots and diverges: |1 - 2*1.1| = 1.2 > 1
    big, y = SGD(lr=1.1), np.array([1.0])
    for _ in range(10):
        y = big.step(y, 2.0 * y)
    assert abs(y[0]) > 1.0


# AI Example 342: SGD with (heavy-ball) momentum
class Momentum:
    def __init__(self, lr: float, mu: float = 0.9) -> None:
        self.lr, self.mu = lr, mu
        self.v: Array | None = None  # velocity: a running sum of past gradients

    def step(self, params: Array, grads: Array) -> Array:
        if self.v is None:
            self.v = np.zeros_like(params)
        self.v = self.mu * self.v + grads
        return params - self.lr * self.v


def test_342_sgd_momentum() -> None:
    opt = Momentum(lr=0.1, mu=0.9)
    g = np.array([1.0])
    p = opt.step(np.array([0.0]), g)  # v = 1
    np.testing.assert_allclose(p, [-0.1])
    p = opt.step(p, g)  # v = 0.9 + 1 = 1.9
    np.testing.assert_allclose(p, [-0.1 - 0.19])
    # With a constant gradient the velocity approaches g / (1 - mu): a 10x bigger step for mu=0.9
    for _ in range(200):
        opt.step(p, g)
    assert opt.v is not None
    np.testing.assert_allclose(opt.v, [1.0 / (1.0 - 0.9)], rtol=1e-6)


# AI Example 343: Nesterov accelerated gradient
class Nesterov:
    """PyTorch-style Nesterov: the update uses g + mu*v, i.e. it peeks one momentum step ahead."""

    def __init__(self, lr: float, mu: float = 0.9) -> None:
        self.lr, self.mu = lr, mu
        self.v: Array | None = None

    def step(self, params: Array, grads: Array) -> Array:
        if self.v is None:
            self.v = np.zeros_like(params)
        self.v = self.mu * self.v + grads
        return params - self.lr * (grads + self.mu * self.v)


def test_343_nesterov() -> None:
    p0, g = np.array([1.0]), np.array([1.0])
    classical = Momentum(0.1, 0.9).step(p0, g)
    nesterov = Nesterov(0.1, 0.9).step(p0, g)
    np.testing.assert_allclose(classical, [0.9])
    np.testing.assert_allclose(nesterov, [1.0 - 0.1 * (1.0 + 0.9 * 1.0)])  # 0.81: bigger first step
    # Still converges on f(x) = 0.5 * x^2 (gradient x)
    opt, x = Nesterov(0.1, 0.9), np.array([5.0])
    for _ in range(200):
        x = opt.step(x, x)
    assert abs(x[0]) < 1e-3


# AI Example 344: RMSProp adapts the step per parameter
class RMSProp:
    def __init__(self, lr: float, rho: float = 0.9, eps: float = 1e-8) -> None:
        self.lr, self.rho, self.eps = lr, rho, eps
        self.s: Array | None = None  # running average of squared gradients

    def step(self, params: Array, grads: Array) -> Array:
        if self.s is None:
            self.s = np.zeros_like(params)
        self.s = self.rho * self.s + (1.0 - self.rho) * grads**2
        return params - self.lr * grads / (np.sqrt(self.s) + self.eps)


def test_344_rmsprop() -> None:
    # Gradients with wildly different scales give comparable step sizes
    opt = RMSProp(lr=0.01)
    p = opt.step(np.zeros(2), np.array([1e-3, 1e3]))
    step = np.abs(p)
    np.testing.assert_allclose(step[0], step[1], rtol=1e-4)
    # First step: s = 0.1 g^2 so step = lr / sqrt(0.1) ~ 3.16 * lr (a known RMSProp warm-up quirk)
    np.testing.assert_allclose(step[1], 0.01 / math.sqrt(0.1), rtol=1e-6)
    assert np.all(p < 0)  # moves against a positive gradient
    # Plain SGD would take steps differing by 6 orders of magnitude
    sgd = np.abs(SGD(0.01).step(np.zeros(2), np.array([1e-3, 1e3])))
    assert sgd[1] / sgd[0] == pytest.approx(1e6)


# AI Example 345: Adam and the role of bias correction
class Adam:
    def __init__(
        self,
        lr: float = 1e-3,
        beta1: float = 0.9,
        beta2: float = 0.999,
        eps: float = 1e-8,
        bias_correction: bool = True,
        weight_decay: float = 0.0,
        decoupled: bool = False,
    ) -> None:
        self.lr, self.b1, self.b2, self.eps = lr, beta1, beta2, eps
        self.bias_correction = bias_correction
        self.wd, self.decoupled = weight_decay, decoupled
        self.m: Array | None = None
        self.v: Array | None = None
        self.t = 0

    def step(self, params: Array, grads: Array) -> Array:
        if self.m is None or self.v is None:
            self.m, self.v = np.zeros_like(params), np.zeros_like(params)
        if self.wd and not self.decoupled:
            grads = grads + self.wd * params  # classic L2: decay flows through the adaptive scaling
        self.t += 1
        self.m = self.b1 * self.m + (1.0 - self.b1) * grads
        self.v = self.b2 * self.v + (1.0 - self.b2) * grads**2
        m_hat, v_hat = self.m, self.v
        if self.bias_correction:
            m_hat = self.m / (1.0 - self.b1**self.t)  # m and v start at 0, so early values are too small
            v_hat = self.v / (1.0 - self.b2**self.t)
        new = params - self.lr * m_hat / (np.sqrt(v_hat) + self.eps)
        if self.wd and self.decoupled:
            new = new - self.lr * self.wd * params  # AdamW: shrink weights directly
        return new


def test_345_adam_bias_correction() -> None:
    g = np.array([2.0])
    corrected = Adam(lr=0.1, bias_correction=True).step(np.zeros(1), g)
    raw = Adam(lr=0.1, bias_correction=False).step(np.zeros(1), g)
    # Corrected first step is ~ lr (m_hat = g, v_hat = g^2), independent of gradient scale
    np.testing.assert_allclose(corrected, [-0.1], rtol=1e-6)
    # Uncorrected: m = 0.1 g, sqrt(v) = sqrt(0.001) |g|  ->  step = lr * 0.1 / 0.0316 = 3.16 lr
    np.testing.assert_allclose(raw, [-0.1 * 0.1 / math.sqrt(0.001)], rtol=1e-6)
    # As t grows 1 - beta^t -> 1 so the correction fades away
    assert 1.0 - 0.9**100 == pytest.approx(1.0, abs=1e-4)
    assert 1.0 - 0.999**1 == pytest.approx(0.001)


# AI Example 346: Optimizer comparison on an ill-conditioned 2-D quadratic bowl
def bowl(p: Array) -> float:
    """f(x, y) = 0.5 * (x^2 + 10 y^2): steep in y, shallow in x (condition number 10)."""
    return float(0.5 * (p[0] ** 2 + 10.0 * p[1] ** 2))


def bowl_grad(p: Array) -> Array:
    return np.array([p[0], 10.0 * p[1]])


def run(opt: Optimizer, steps: int, start: tuple[float, float] = (5.0, 5.0)) -> float:
    p = np.array(start, dtype=np.float64)
    for _ in range(steps):
        p = opt.step(p, bowl_grad(p))
    return bowl(p)


def test_346_optimizer_comparison_on_quadratic() -> None:
    start_loss = bowl(np.array([5.0, 5.0]))
    steps = 100
    results = {
        "sgd": run(SGD(0.01), steps),
        "momentum": run(Momentum(0.01, 0.9), steps),
        "nesterov": run(Nesterov(0.01, 0.9), steps),
        "rmsprop": run(RMSProp(0.05), steps),
        "adam": run(Adam(0.3), steps),
    }
    # Every optimizer makes real progress
    for name, final in results.items():
        assert final < 0.1 * start_loss, name
    # Momentum accelerates along the shallow direction where plain SGD crawls
    assert results["momentum"] < results["sgd"]
    assert results["nesterov"] < results["sgd"]


# AI Example 347: Weight decay, L2 penalty vs decoupled (AdamW)
def test_347_weight_decay() -> None:
    # SGD with L2: grad_total = grad + wd * w, so with zero data gradient w shrinks by (1 - lr*wd)
    lr, wd = 0.1, 0.5
    w = np.array([2.0, -4.0])
    opt = SGD(lr)
    for _ in range(3):
        w = opt.step(w, 0.0 * w + wd * w)
    np.testing.assert_allclose(w, np.array([2.0, -4.0]) * (1.0 - lr * wd) ** 3)

    # With Adam the two flavours differ: coupled decay is normalised away into a ~constant step,
    # decoupled decay (AdamW) keeps shrinking in proportion to the weight.
    w0 = np.array([10.0, 0.1])
    zero = np.zeros(2)
    coupled = Adam(lr=0.01, weight_decay=0.1, decoupled=False).step(w0, zero)
    decoupled = Adam(lr=0.01, weight_decay=0.1, decoupled=True).step(w0, zero)
    np.testing.assert_allclose(w0 - coupled, [0.01, 0.01], rtol=1e-4)  # same absolute shrink for both
    np.testing.assert_allclose(1.0 - decoupled / w0, [0.001, 0.001], rtol=1e-9)  # same relative shrink


# AI Example 348: Gradient clipping by global norm
def clip_by_global_norm(grads: list[Array], max_norm: float) -> tuple[list[Array], float]:
    """Rescale all gradients together if their joint L2 norm exceeds max_norm."""
    total = math.sqrt(sum(float(np.sum(g**2)) for g in grads))
    scale = min(1.0, max_norm / (total + 1e-12))
    return [g * scale for g in grads], total


def test_348_gradient_clipping_by_norm() -> None:
    grads = [np.array([3.0, 0.0]), np.array([[0.0, 4.0]])]
    clipped, norm = clip_by_global_norm(grads, max_norm=1.0)
    assert norm == pytest.approx(5.0)
    new_norm = math.sqrt(sum(float(np.sum(g**2)) for g in clipped))
    assert new_norm == pytest.approx(1.0, rel=1e-9)
    # Direction is preserved (all tensors are scaled by the same factor)
    np.testing.assert_allclose(clipped[0], [0.6, 0.0])
    np.testing.assert_allclose(clipped[1], [[0.0, 0.8]])
    # Small gradients are left untouched
    untouched, _ = clip_by_global_norm(grads, max_norm=10.0)
    np.testing.assert_array_equal(untouched[0], grads[0])
    # Used against exploding gradients in RNNs and transformer training (e.g. max_norm=1.0)


# AI Example 349: Learning-rate schedules, step decay, cosine annealing and warmup
def step_decay(base_lr: float, epoch: int, step_size: int, gamma: float = 0.1) -> float:
    return base_lr * gamma ** (epoch // step_size)


def cosine_lr(base_lr: float, t: int, total: int, min_lr: float = 0.0) -> float:
    return min_lr + 0.5 * (base_lr - min_lr) * (1.0 + math.cos(math.pi * t / total))


def warmup_lr(base_lr: float, t: int, warmup_steps: int) -> float:
    """Linear ramp from ~0 up to base_lr, then constant; protects Adam early in training."""
    return base_lr * min(1.0, (t + 1) / warmup_steps)


def test_349_learning_rate_schedules() -> None:
    # Step decay: drop by 10x every 30 epochs
    assert step_decay(0.1, 0, 30) == pytest.approx(0.1)
    assert step_decay(0.1, 29, 30) == pytest.approx(0.1)
    assert step_decay(0.1, 30, 30) == pytest.approx(0.01)
    assert step_decay(0.1, 65, 30) == pytest.approx(0.001)
    # Cosine: starts at base, halfway is the midpoint, ends at min_lr, never increases
    assert cosine_lr(1.0, 0, 100) == pytest.approx(1.0)
    assert cosine_lr(1.0, 50, 100) == pytest.approx(0.5)
    assert cosine_lr(1.0, 100, 100, min_lr=0.1) == pytest.approx(0.1)
    curve = [cosine_lr(1.0, t, 100) for t in range(101)]
    assert all(b <= a for a, b in zip(curve, curve[1:], strict=False))
    # Warmup: linear ramp then plateau
    ramp = [warmup_lr(1.0, t, 4) for t in range(6)]
    np.testing.assert_allclose(ramp, [0.25, 0.5, 0.75, 1.0, 1.0, 1.0])
    # Transformers combine both: warmup followed by cosine decay
    assert warmup_lr(1.0, 0, 10) < cosine_lr(1.0, 10, 100) < 1.0


# AI Example 350: Verify an Adam update against a hand-computed first step
def test_350_adam_first_step_by_hand() -> None:
    lr, b1, b2, eps = 0.001, 0.9, 0.999, 1e-8
    p = np.array([1.0, 1.0])
    g = np.array([0.5, -2.0])
    opt = Adam(lr=lr, beta1=b1, beta2=b2, eps=eps)
    new = opt.step(p, g)
    # Hand computation for t = 1:
    #   m = 0.1 * g        = [0.05, -0.2]
    #   v = 0.001 * g^2    = [0.00025, 0.004]
    #   m_hat = m / 0.1    = g
    #   v_hat = v / 0.001  = g^2
    #   step  = lr * g / (|g| + eps) ~ lr * sign(g) = [0.001, -0.001]
    assert opt.m is not None and opt.v is not None
    np.testing.assert_allclose(opt.m, [0.05, -0.2])
    np.testing.assert_allclose(opt.v, [0.00025, 0.004])
    np.testing.assert_allclose(new, [1.0 - 0.001, 1.0 + 0.001], rtol=1e-6)
    assert opt.t == 1
    # The very first Adam step has magnitude ~lr for every parameter, whatever the gradient size
    np.testing.assert_allclose(np.abs(new - p), [lr, lr], rtol=1e-6)

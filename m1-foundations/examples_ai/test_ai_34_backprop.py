"""Backpropagation from scratch: chain rule, layer gradients, gradient checking, autograd.

AI Examples 331-340: scalar chain rule, Dense backward, ReLU backward, MSE backward,
a full 2-layer network verified by finite differences, training on XOR, a tiny autograd
`Value` class, gradient accumulation, zeroing gradients, and a regression training loop.

Run with: pytest m1-foundations/examples_ai/test_ai_34_backprop.py -q
"""

import math
from collections.abc import Callable
from typing import Self

import numpy as np
import pytest
from numpy.typing import NDArray

type Array = NDArray[np.float64]
type Params = dict[str, Array]


# AI Example 331: Chain rule by hand on a scalar function
def scalar_forward(w: float, x: float, b: float) -> tuple[float, float]:
    """L = tanh(w*x + b)^2. Returns (L, dL/dw) with the gradient derived by the chain rule."""
    u = w * x + b  # step 1: affine
    v = math.tanh(u)  # step 2: nonlinearity
    loss = v * v  # step 3: squared
    dloss_dv = 2.0 * v
    dv_du = 1.0 - v * v  # derivative of tanh
    du_dw = x
    return loss, dloss_dv * dv_du * du_dw  # multiply local derivatives along the path


def test_331_chain_rule_scalar() -> None:
    w, x, b = 0.7, -1.3, 0.2
    loss, grad = scalar_forward(w, x, b)
    h = 1e-6
    numeric = (scalar_forward(w + h, x, b)[0] - scalar_forward(w - h, x, b)[0]) / (2 * h)
    assert grad == pytest.approx(numeric, rel=1e-6)
    assert loss == pytest.approx(math.tanh(w * x + b) ** 2)
    # If tanh is saturated the gradient vanishes: the classic vanishing-gradient problem
    _, saturated = scalar_forward(w, 50.0, 0.0)
    assert abs(saturated) < 1e-12


# AI Example 332: Manual backprop through a Dense layer
def dense_forward(x: Array, w: Array, b: Array) -> Array:
    return x @ w + b


def dense_backward(x: Array, w: Array, dout: Array) -> tuple[Array, Array, Array]:
    """Given dL/dout, return (dL/dx, dL/dW, dL/db). Shapes match the forward tensors."""
    dx = dout @ w.T
    dw = x.T @ dout
    db = dout.sum(axis=0)  # bias is broadcast over the batch, so gradients sum over it
    return dx, dw, db


def test_332_dense_backward() -> None:
    rng = np.random.default_rng(332)
    x, w, b = rng.normal(size=(5, 3)), rng.normal(size=(3, 2)), rng.normal(size=2)
    g = rng.normal(size=(5, 2))  # arbitrary upstream gradient: L = sum(out * g)
    dx, dw, db = dense_backward(x, w, g)
    assert (dx.shape, dw.shape, db.shape) == (x.shape, w.shape, b.shape)

    def loss(w_: Array) -> float:
        return float(np.sum(dense_forward(x, w_, b) * g))

    numeric = np.zeros_like(w)
    h = 1e-6
    for idx in np.ndindex(*w.shape):
        wp, wm = w.copy(), w.copy()
        wp[idx] += h
        wm[idx] -= h
        numeric[idx] = (loss(wp) - loss(wm)) / (2 * h)
    np.testing.assert_allclose(dw, numeric, rtol=1e-6, atol=1e-8)
    np.testing.assert_allclose(db, g.sum(axis=0))


# AI Example 333: ReLU backward passes gradient only where the input was positive
def relu_forward(x: Array) -> Array:
    return np.maximum(0.0, x)


def relu_backward(x: Array, dout: Array) -> Array:
    return dout * (x > 0)  # boolean mask acts as the local derivative


def test_333_relu_backward() -> None:
    x = np.array([[-2.0, 0.5], [3.0, -0.1]])
    dout = np.array([[10.0, 20.0], [30.0, 40.0]])
    np.testing.assert_array_equal(relu_backward(x, dout), [[0.0, 20.0], [30.0, 0.0]])
    # Neurons with negative input get zero gradient: they do not learn from this sample
    assert relu_backward(-np.ones(4), np.ones(4)).sum() == 0.0
    assert relu_forward(x).shape == relu_backward(x, dout).shape


# AI Example 334: MSE loss and its gradient
def mse_forward(pred: Array, target: Array) -> float:
    return float(np.mean((pred - target) ** 2))


def mse_backward(pred: Array, target: Array) -> Array:
    """d/dpred mean((pred - target)^2) = 2 (pred - target) / N where N counts every element."""
    return 2.0 * (pred - target) / pred.size


def test_334_mse_backward() -> None:
    rng = np.random.default_rng(334)
    pred, target = rng.normal(size=(4, 2)), rng.normal(size=(4, 2))
    grad = mse_backward(pred, target)
    numeric = np.zeros_like(pred)
    h = 1e-6
    for idx in np.ndindex(*pred.shape):
        pp, pm = pred.copy(), pred.copy()
        pp[idx] += h
        pm[idx] -= h
        numeric[idx] = (mse_forward(pp, target) - mse_forward(pm, target)) / (2 * h)
    np.testing.assert_allclose(grad, numeric, rtol=1e-6, atol=1e-9)
    assert np.all(mse_backward(target, target) == 0.0)  # no error -> no gradient


# AI Example 335: Full 2-layer network gradients verified with a finite-difference gradient check
def init_params(rng: np.random.Generator, n_in: int, n_hidden: int, n_out: int) -> Params:
    return {
        "w1": rng.normal(0.0, 1.0, size=(n_in, n_hidden)),
        "b1": rng.normal(0.0, 0.1, size=n_hidden),
        "w2": rng.normal(0.0, 1.0, size=(n_hidden, n_out)),
        "b2": rng.normal(0.0, 0.1, size=n_out),
    }


def net_loss(params: Params, x: Array, y: Array) -> float:
    h = np.tanh(dense_forward(x, params["w1"], params["b1"]))
    return mse_forward(dense_forward(h, params["w2"], params["b2"]), y)


def net_loss_and_grads(params: Params, x: Array, y: Array) -> tuple[float, Params]:
    """Forward then backward through dense -> tanh -> dense -> MSE."""
    z1 = dense_forward(x, params["w1"], params["b1"])
    h = np.tanh(z1)
    pred = dense_forward(h, params["w2"], params["b2"])
    loss = mse_forward(pred, y)
    dpred = mse_backward(pred, y)
    dh, dw2, db2 = dense_backward(h, params["w2"], dpred)
    dz1 = dh * (1.0 - h**2)  # tanh backward
    _, dw1, db1 = dense_backward(x, params["w1"], dz1)
    return loss, {"w1": dw1, "b1": db1, "w2": dw2, "b2": db2}


def numerical_grads(params: Params, x: Array, y: Array, h: float = 1e-6) -> Params:
    out: Params = {}
    for name, p in params.items():
        g = np.zeros_like(p)
        for idx in np.ndindex(*p.shape):
            old = p[idx]
            p[idx] = old + h
            plus = net_loss(params, x, y)
            p[idx] = old - h
            minus = net_loss(params, x, y)
            p[idx] = old  # always restore the parameter
            g[idx] = (plus - minus) / (2 * h)
        out[name] = g
    return out


def test_335_two_layer_gradient_check() -> None:
    rng = np.random.default_rng(335)
    params = init_params(rng, 3, 4, 2)
    x, y = rng.normal(size=(6, 3)), rng.normal(size=(6, 2))
    _, analytic = net_loss_and_grads(params, x, y)
    numeric = numerical_grads(params, x, y)
    for name in params:
        assert analytic[name].shape == params[name].shape
        np.testing.assert_allclose(analytic[name], numeric[name], rtol=1e-5, atol=1e-8, err_msg=name)
    # Gradient checking is how you debug a hand-written backward pass; never leave it on in training


# AI Example 336: Train a tiny net on XOR with a capped number of epochs
def test_336_train_xor() -> None:
    x = np.array([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]])
    y = np.array([[0.0], [1.0], [1.0], [0.0]])
    params = init_params(np.random.default_rng(1), 2, 4, 1)
    lr, threshold, max_epochs = 0.2, 0.01, 5000
    loss = math.inf
    epochs_used = 0
    for epochs_used in range(1, max_epochs + 1):  # noqa: B007 - we report the count
        loss, grads = net_loss_and_grads(params, x, y)
        if loss < threshold:
            break
        for k in params:
            params[k] -= lr * grads[k]  # in-place SGD step
    assert loss < threshold, f"did not converge in {max_epochs} epochs (loss={loss:.4f})"
    assert epochs_used < max_epochs
    pred = dense_forward(np.tanh(dense_forward(x, params["w1"], params["b1"])), params["w2"], params["b2"])
    np.testing.assert_array_equal((pred > 0.5).astype(int), y.astype(int))  # all four XOR cases correct


# AI Example 337: A tiny autograd engine (micrograd style)
class Value:
    """A scalar that remembers how it was computed so gradients can flow backwards."""

    def __init__(self, data: float, children: tuple["Value", ...] = ()) -> None:
        self.data = float(data)
        self.grad = 0.0
        self._prev = children
        self._backward: Callable[[], None] = lambda: None

    def __add__(self, other: "Value | float") -> "Value":
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data + other.data, (self, other))

        def _backward() -> None:
            self.grad += out.grad  # d(a+b)/da = 1
            other.grad += out.grad

        out._backward = _backward
        return out

    def __mul__(self, other: "Value | float") -> "Value":
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data * other.data, (self, other))

        def _backward() -> None:
            self.grad += other.data * out.grad  # d(a*b)/da = b
            other.grad += self.data * out.grad

        out._backward = _backward
        return out

    def __radd__(self, other: float) -> "Value":
        return self + other

    def __rmul__(self, other: float) -> "Value":
        return self * other

    def __neg__(self) -> "Value":
        return self * -1.0

    def __sub__(self, other: "Value | float") -> "Value":
        return self + (-other if isinstance(other, Value) else -other)

    def tanh(self) -> "Value":
        t = math.tanh(self.data)
        out = Value(t, (self,))

        def _backward() -> None:
            self.grad += (1.0 - t * t) * out.grad

        out._backward = _backward
        return out

    def relu(self) -> "Value":
        out = Value(max(0.0, self.data), (self,))

        def _backward() -> None:
            self.grad += (1.0 if self.data > 0 else 0.0) * out.grad

        out._backward = _backward
        return out

    def topo_order(self) -> list["Value"]:
        order: list[Value] = []
        seen: set[int] = set()

        def visit(v: Value) -> None:
            if id(v) not in seen:
                seen.add(id(v))
                for child in v._prev:
                    visit(child)
                order.append(v)

        visit(self)
        return order

    def backward(self) -> Self:
        """Seed d(self)/d(self)=1 and apply each node's local rule in reverse topological order."""
        self.grad = 1.0
        for node in reversed(self.topo_order()):
            node._backward()
        return self


def test_337_tiny_autograd() -> None:
    def f(a: float, b: float, c: float) -> float:
        return math.tanh(a * b + c) + max(0.0, a) * 3.0 - b

    a, b, c = Value(0.5), Value(-1.5), Value(2.0)
    out = ((a * b + c).tanh() + a.relu() * 3.0) - b
    assert out.data == pytest.approx(f(0.5, -1.5, 2.0))
    out.backward()
    h = 1e-6
    numeric = [
        (f(0.5 + h, -1.5, 2.0) - f(0.5 - h, -1.5, 2.0)) / (2 * h),
        (f(0.5, -1.5 + h, 2.0) - f(0.5, -1.5 - h, 2.0)) / (2 * h),
        (f(0.5, -1.5, 2.0 + h) - f(0.5, -1.5, 2.0 - h)) / (2 * h),
    ]
    assert [a.grad, b.grad, c.grad] == pytest.approx(numeric, rel=1e-6)
    # relu kills the gradient for a negative input
    n = Value(-2.0)
    n.relu().backward()
    assert n.grad == 0.0


# AI Example 338: Gradient accumulation across micro-batches
def test_338_gradient_accumulation() -> None:
    # A node used twice receives the SUM of both gradient paths: d(x*x + x)/dx = 2x + 1
    x = Value(3.0)
    (x * x + x).backward()
    assert x.grad == pytest.approx(7.0)

    # Same idea across backward calls: gradients of per-sample losses add up on a shared weight,
    # which is how you simulate a big batch with several small ones on limited memory.
    samples = [(1.0, 2.0), (2.0, 3.0), (-1.0, 0.5)]
    w = Value(0.8)
    for xi, yi in samples:
        err = w * xi - yi
        (err * err).backward()  # no zeroing between calls -> accumulates in w.grad
    expected = sum(2.0 * (0.8 * xi - yi) * xi for xi, yi in samples)
    assert w.grad == pytest.approx(expected)


# AI Example 339: Zeroing gradients between steps
def zero_grad(root: Value) -> None:
    for node in root.topo_order():
        node.grad = 0.0


def test_339_zeroing_gradients() -> None:
    a, b = Value(2.0), Value(5.0)
    y = a * b
    y.backward()
    assert (a.grad, b.grad) == (5.0, 2.0)
    y.backward()  # forgot to zero: gradients silently double
    assert (a.grad, b.grad) == (10.0, 4.0)
    zero_grad(y)
    assert (a.grad, b.grad, y.grad) == (0.0, 0.0, 0.0)
    y.backward()
    assert (a.grad, b.grad) == (5.0, 2.0)  # back to the true gradient
    # PyTorch needs the same discipline: optimizer.zero_grad() once per step


# AI Example 340: Loss decreases over gradient-descent steps on a small regression problem
def test_340_loss_decreases_during_training() -> None:
    rng = np.random.default_rng(340)
    x = rng.uniform(-1.0, 1.0, size=(40, 2))
    y = (np.sin(2.0 * x[:, :1]) + 0.5 * x[:, 1:]).astype(np.float64)  # smooth nonlinear target
    params = init_params(rng, 2, 8, 1)
    lr = 0.1
    losses: list[float] = []
    for _ in range(150):
        loss, grads = net_loss_and_grads(params, x, y)
        losses.append(loss)
        for k in params:
            params[k] -= lr * grads[k]
    # Small step size on a smooth loss -> monotone decrease
    assert all(later <= earlier + 1e-12 for earlier, later in zip(losses, losses[1:], strict=False))
    assert losses[-1] < 0.5 * losses[0]
    assert losses[-1] < 0.1

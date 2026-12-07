"""Multi-layer perceptron forward pass: layers, initialisation, composition.

AI Examples 321-330: Dense layer, 2-layer MLP, parameter counting, He/Xavier init,
batch equivalence, XOR with hand-set weights, batch-size shapes, Sequential container,
seeded determinism, and why stacked linear layers collapse.

Run with: pytest m1-foundations/examples_ai/test_ai_33_mlp_forward.py -q
"""

import numpy as np
import pytest
from numpy.typing import NDArray

type Array = NDArray[np.float64]


def relu(x: Array) -> Array:
    return np.maximum(0.0, x)


# AI Example 321: A Dense (fully connected) layer with weight/bias shapes
class Dense:
    """y = x @ W + b with W of shape (in_features, out_features) and b of shape (out_features,)."""

    def __init__(self, in_features: int, out_features: int, rng: np.random.Generator) -> None:
        # He initialisation: std = sqrt(2 / fan_in), suited to ReLU
        self.W: Array = rng.normal(0.0, np.sqrt(2.0 / in_features), size=(in_features, out_features))
        self.b: Array = np.zeros(out_features)

    def forward(self, x: Array) -> Array:
        return x @ self.W + self.b


def test_321_dense_layer_shapes() -> None:
    layer = Dense(4, 3, np.random.default_rng(321))
    assert layer.W.shape == (4, 3)  # (fan_in, fan_out): one column per output neuron
    assert layer.b.shape == (3,)
    assert np.all(layer.b == 0.0)  # biases usually start at zero
    out = layer.forward(np.ones((5, 4)))
    assert out.shape == (5, 3)
    # With zero input the output is exactly the bias
    layer.b = np.array([1.0, 2.0, 3.0])
    np.testing.assert_allclose(layer.forward(np.zeros((2, 4))), [[1.0, 2.0, 3.0]] * 2)


# AI Example 322: Forward pass of a 2-layer MLP, checked against manual maths
def mlp_forward(x: Array, w1: Array, b1: Array, w2: Array, b2: Array) -> Array:
    hidden = relu(x @ w1 + b1)
    return hidden @ w2 + b2


def test_322_two_layer_mlp_forward() -> None:
    x = np.array([[1.0, -2.0]])
    w1 = np.array([[1.0, 0.5, -1.0], [0.5, -1.0, 2.0]])
    b1 = np.array([0.0, 0.5, -1.0])
    w2 = np.array([[1.0], [2.0], [3.0]])
    b2 = np.array([0.25])
    # pre-activation: [1 - 1, 0.5 + 2 + 0.5, -1 - 4 - 1] = [0, 3, -6] -> relu -> [0, 3, 0]
    out = mlp_forward(x, w1, b1, w2, b2)
    np.testing.assert_allclose(out, [[0.0 * 1 + 3.0 * 2 + 0.0 * 3 + 0.25]])
    assert out.shape == (1, 1)


# AI Example 323: Parameter count formula
def count_params(layer_sizes: list[int]) -> int:
    """Sum over layers of (fan_in * fan_out + fan_out): weights plus biases."""
    return sum(i * o + o for i, o in zip(layer_sizes[:-1], layer_sizes[1:], strict=True))


def test_323_parameter_count() -> None:
    assert count_params([784, 128, 10]) == 784 * 128 + 128 + 128 * 10 + 10 == 101_770
    assert count_params([2, 2, 1]) == 9
    # Cross-check against real layer objects
    rng = np.random.default_rng(323)
    layers = [Dense(5, 7, rng), Dense(7, 3, rng)]
    actual = sum(layer.W.size + layer.b.size for layer in layers)
    assert actual == count_params([5, 7, 3])
    # Parameters grow with the *product* of neighbouring widths, so doubling width ~ 4x params
    assert count_params([100, 200, 100]) > 3.5 * count_params([50, 100, 50])


# AI Example 324: He and Xavier initialisation variance
def he_init(fan_in: int, fan_out: int, rng: np.random.Generator) -> Array:
    return rng.normal(0.0, np.sqrt(2.0 / fan_in), size=(fan_in, fan_out))


def xavier_init(fan_in: int, fan_out: int, rng: np.random.Generator) -> Array:
    return rng.normal(0.0, np.sqrt(2.0 / (fan_in + fan_out)), size=(fan_in, fan_out))


def test_324_he_xavier_init_variance() -> None:
    rng = np.random.default_rng(324)
    fan_in, fan_out = 500, 400
    he = he_init(fan_in, fan_out, rng)
    xa = xavier_init(fan_in, fan_out, rng)
    assert he.var() == pytest.approx(2.0 / fan_in, rel=0.03)
    assert xa.var() == pytest.approx(2.0 / (fan_in + fan_out), rel=0.03)
    assert abs(he.mean()) < 0.01
    # Why it matters: with He init and ReLU, signal scale is roughly preserved through depth
    x = rng.normal(size=(256, 300))
    h = x
    for _ in range(5):
        h = relu(h @ he_init(300, 300, rng))
    ratio = np.mean(h**2) / np.mean(x**2)
    assert 0.5 < ratio < 2.0  # neither vanishing nor exploding after 5 layers


# AI Example 325: Batched forward equals sample-by-sample forward
def test_325_batch_vs_single_equivalence() -> None:
    rng = np.random.default_rng(325)
    layer = Dense(6, 4, rng)
    layer.b = rng.normal(size=4)
    batch = rng.normal(size=(7, 6))
    batched = relu(layer.forward(batch))
    one_by_one = np.stack([relu(layer.forward(row[None, :]))[0] for row in batch])
    np.testing.assert_allclose(batched, one_by_one)
    # A 1-D vector also works because @ broadcasts; the bias is added to the single row
    np.testing.assert_allclose(layer.forward(batch[0]), layer.forward(batch)[0])
    # Batching is purely a speed trick: samples never influence one another in the forward pass


# AI Example 326: XOR solved by a 2-2-1 network with hand-set weights
def test_326_xor_with_handset_weights() -> None:
    # XOR is not linearly separable; one hidden ReLU layer is enough.
    # h1 = relu(x1 + x2)       (counts how many inputs are on)
    # h2 = relu(x1 + x2 - 1)   (fires only when both are on)
    # out = h1 - 2*h2
    w1 = np.array([[1.0, 1.0], [1.0, 1.0]])
    b1 = np.array([0.0, -1.0])
    w2 = np.array([[1.0], [-2.0]])
    b2 = np.array([0.0])
    x = np.array([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]])
    out = mlp_forward(x, w1, b1, w2, b2)
    np.testing.assert_allclose(out.ravel(), [0.0, 1.0, 1.0, 0.0])


# AI Example 327: Output shape for different batch sizes
@pytest.mark.parametrize("batch_size", [1, 2, 17, 64])
def test_327_output_shape_for_batch_sizes(batch_size: int) -> None:
    rng = np.random.default_rng(327)
    w1, b1 = rng.normal(size=(8, 16)), np.zeros(16)
    w2, b2 = rng.normal(size=(16, 3)), np.zeros(3)
    out = mlp_forward(rng.normal(size=(batch_size, 8)), w1, b1, w2, b2)
    assert out.shape == (batch_size, 3)  # leading (batch) axis is preserved, features change


# AI Example 328: Layer composition with a Sequential container
class ReLU:
    def forward(self, x: Array) -> Array:
        return relu(x)


class Sequential:
    """Applies each layer's forward() in order, like torch.nn.Sequential."""

    def __init__(self, *layers: Dense | ReLU) -> None:
        self.layers = list(layers)

    def forward(self, x: Array) -> Array:
        for layer in self.layers:
            x = layer.forward(x)
        return x


def test_328_sequential_composition() -> None:
    rng = np.random.default_rng(328)
    d1, d2 = Dense(4, 8, rng), Dense(8, 2, rng)
    d1.b = rng.normal(size=8)
    net = Sequential(d1, ReLU(), d2)
    x = rng.normal(size=(5, 4))
    manual = d2.forward(relu(d1.forward(x)))
    np.testing.assert_allclose(net.forward(x), manual)
    assert net.forward(x).shape == (5, 2)
    assert len(net.layers) == 3
    # An empty Sequential is the identity function
    np.testing.assert_array_equal(Sequential().forward(x), x)


# AI Example 329: Seeded RNG makes initialisation reproducible
def build_net(seed: int) -> Sequential:
    rng = np.random.default_rng(seed)
    return Sequential(Dense(3, 5, rng), ReLU(), Dense(5, 2, rng))


def test_329_determinism_with_seed() -> None:
    x = np.random.default_rng(0).normal(size=(4, 3))
    a, b, c = build_net(42), build_net(42), build_net(43)
    np.testing.assert_array_equal(a.forward(x), b.forward(x))  # same seed -> bit-identical
    assert not np.allclose(a.forward(x), c.forward(x))  # different seed -> different network
    # Reproducible experiments: always log and fix the seed


# AI Example 330: Without nonlinearity, stacked linear layers collapse to one
def test_330_linear_layers_collapse_without_nonlinearity() -> None:
    rng = np.random.default_rng(330)
    l1, l2 = Dense(4, 6, rng), Dense(6, 3, rng)
    l1.b, l2.b = rng.normal(size=6), rng.normal(size=3)
    x = rng.normal(size=(9, 4))
    deep_linear = l2.forward(l1.forward(x))
    # (xW1 + b1)W2 + b2 = x(W1 W2) + (b1 W2 + b2): a single affine map
    w_eff = l1.W @ l2.W
    b_eff = l1.b @ l2.W + l2.b
    np.testing.assert_allclose(deep_linear, x @ w_eff + b_eff)
    assert w_eff.shape == (4, 3)
    # With ReLU in between the collapse no longer holds: depth now adds expressiveness
    with_relu = l2.forward(relu(l1.forward(x)))
    assert not np.allclose(with_relu, x @ w_eff + b_eff)

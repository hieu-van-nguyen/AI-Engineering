"""Vectorization with NumPy: replacing Python loops with array operations.

Topic: loop vs vectorized code, dot products, sigmoid, batched linear layers,
np.vectorize caveats, cumulative ops, pairwise distances, einsum, in-place
operations and strides/views.

AI Examples 051-060.
"""

import numpy as np
import pytest
from numpy.lib.stride_tricks import sliding_window_view
from numpy.typing import NDArray

type FloatArray = NDArray[np.float64]


# AI Example 051: Loop and vectorized standardization give the same result
def standardize_loop(values: list[float]) -> list[float]:
    mean = sum(values) / len(values)
    var = sum((v - mean) ** 2 for v in values) / len(values)
    std = var**0.5
    return [(v - mean) / std for v in values]


def standardize_vec(values: FloatArray) -> FloatArray:
    # Feature scaling (z-score) is the first step of most ML pipelines.
    return (values - values.mean()) / values.std()


def test_051_loop_vs_vectorized_equivalence() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(5.0, 3.0, size=200)
    looped = np.array(standardize_loop(x.tolist()))
    vectorized = standardize_vec(x)
    np.testing.assert_allclose(looped, vectorized, rtol=1e-10, atol=1e-12)
    assert vectorized.mean() == pytest.approx(0.0, abs=1e-12)
    assert vectorized.std() == pytest.approx(1.0)


# AI Example 052: Dot product as the core of similarity scores
def dot_loop(a: list[float], b: list[float]) -> float:
    total = 0.0
    for x, y in zip(a, b, strict=True):
        total += x * y
    return total


def cosine_similarity(a: FloatArray, b: FloatArray) -> float:
    # Embedding retrieval ranks documents by exactly this quantity.
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def test_052_dot_product() -> None:
    rng = np.random.default_rng(1)
    a, b = rng.normal(size=16), rng.normal(size=16)
    assert dot_loop(a.tolist(), b.tolist()) == pytest.approx(float(np.dot(a, b)))
    assert float(a @ b) == pytest.approx(float(np.sum(a * b)))
    assert cosine_similarity(a, a) == pytest.approx(1.0)
    assert cosine_similarity(a, -a) == pytest.approx(-1.0)
    orthogonal = cosine_similarity(np.array([1.0, 0.0]), np.array([0.0, 2.0]))
    assert orthogonal == pytest.approx(0.0)


# AI Example 053: Numerically stable vectorized sigmoid
def sigmoid(x: FloatArray) -> FloatArray:
    # exp(-x) overflows for very negative x. Using exp(-|x|) never overflows,
    # and the two algebraically equal branches are chosen with np.where.
    e = np.exp(-np.abs(x))
    return np.where(x >= 0, 1.0 / (1.0 + e), e / (1.0 + e))


def test_053_vectorized_sigmoid() -> None:
    x = np.array([-1000.0, -2.0, 0.0, 2.0, 1000.0])
    y = sigmoid(x)  # would emit an overflow RuntimeWarning if naive
    assert y.shape == x.shape
    assert y[0] == pytest.approx(0.0, abs=1e-300)
    assert y[2] == 0.5
    assert y[4] == 1.0
    # Symmetry: sigmoid(-x) == 1 - sigmoid(x)
    np.testing.assert_allclose(sigmoid(-x), 1.0 - y, atol=1e-15)
    assert np.all(np.diff(sigmoid(np.linspace(-5, 5, 50))) > 0)  # monotonic


# AI Example 054: Batch matrix-vector product is a linear layer
def linear_layer_loop(x: FloatArray, w: FloatArray, b: FloatArray) -> FloatArray:
    out = np.empty((x.shape[0], w.shape[0]))
    for i in range(x.shape[0]):
        for j in range(w.shape[0]):
            out[i, j] = float(np.dot(w[j], x[i])) + b[j]
    return out


def test_054_batch_matrix_vector() -> None:
    rng = np.random.default_rng(2)
    batch, d_in, d_out = 8, 5, 3
    x = rng.normal(size=(batch, d_in))
    w = rng.normal(size=(d_out, d_in))
    b = rng.normal(size=d_out)
    fast = x @ w.T + b  # bias (d_out,) broadcasts across the batch axis
    assert fast.shape == (batch, d_out)
    np.testing.assert_allclose(fast, linear_layer_loop(x, w, b), atol=1e-12)
    # A single sample (matrix @ vector) matches the matching batch row.
    np.testing.assert_allclose(w @ x[0] + b, fast[0], atol=1e-12)


# AI Example 055: np.vectorize is a convenience loop, and infers its dtype
def half_or_zero(x: float) -> float:
    return 0 if x <= 0 else x / 2  # first branch returns an int!


def test_055_np_vectorize_caveat() -> None:
    data = np.array([-1.0, 3.0, 5.0])
    # Caveat 1: output dtype is inferred from the FIRST element (int here),
    # so later float results are silently truncated.
    inferred = np.vectorize(half_or_zero)(data)
    assert inferred.dtype.kind == "i"
    np.testing.assert_array_equal(inferred, [0, 1, 2])  # 1.5 -> 1, 2.5 -> 2
    # Fix: declare otypes explicitly.
    explicit = np.vectorize(half_or_zero, otypes=[np.float64])(data)
    np.testing.assert_allclose(explicit, [0.0, 1.5, 2.5])
    # Caveat 2: it does not make code fast; true vectorization does.
    np.testing.assert_allclose(np.where(data <= 0, 0.0, data / 2), explicit)


# AI Example 056: Cumulative operations (running totals and running best)
def running_best(scores: FloatArray) -> FloatArray:
    # Tracks the best validation score so far, as in hyper-parameter search.
    return np.maximum.accumulate(scores)


def test_056_cumulative_ops() -> None:
    x = np.array([3.0, 1.0, 4.0, 1.0, 5.0, 9.0, 2.0])
    np.testing.assert_allclose(np.cumsum(x), [3, 4, 8, 9, 14, 23, 25])
    np.testing.assert_allclose(np.cumprod([1.0, 2.0, 3.0, 4.0]), [1, 2, 6, 24])
    np.testing.assert_allclose(running_best(x), [3, 3, 4, 4, 5, 9, 9])
    # diff is the inverse of cumsum (up to the first element).
    np.testing.assert_allclose(np.diff(np.cumsum(x), prepend=0.0), x)
    # Moving average from a cumulative sum in O(n).
    window = 3
    csum = np.cumsum(np.insert(x, 0, 0.0))
    moving = (csum[window:] - csum[:-window]) / window
    np.testing.assert_allclose(moving, np.convolve(x, np.ones(window) / window, "valid"))


# AI Example 057: Pairwise distances without Python loops
def pairwise_dist_loop(a: FloatArray, b: FloatArray) -> FloatArray:
    out = np.zeros((len(a), len(b)))
    for i, p in enumerate(a):
        for j, q in enumerate(b):
            out[i, j] = np.sqrt(np.sum((p - q) ** 2))
    return out


def pairwise_dist_broadcast(a: FloatArray, b: FloatArray) -> FloatArray:
    # (n,1,d) - (1,m,d) -> (n,m,d), then reduce over the feature axis.
    return np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(axis=-1))


def pairwise_dist_gram(a: FloatArray, b: FloatArray) -> FloatArray:
    # |a-b|^2 = |a|^2 + |b|^2 - 2 a.b avoids the big (n,m,d) temporary.
    sq = (a**2).sum(1)[:, None] + (b**2).sum(1)[None, :] - 2.0 * a @ b.T
    return np.sqrt(np.maximum(sq, 0.0))  # clip tiny negatives from rounding


def test_057_avoid_loops_for_distance() -> None:
    rng = np.random.default_rng(3)
    a, b = rng.normal(size=(6, 4)), rng.normal(size=(5, 4))
    expected = pairwise_dist_loop(a, b)
    assert expected.shape == (6, 5)
    np.testing.assert_allclose(pairwise_dist_broadcast(a, b), expected, atol=1e-12)
    np.testing.assert_allclose(pairwise_dist_gram(a, b), expected, atol=1e-6)
    # Nearest neighbour search (k-NN) is then a single argmin.
    np.testing.assert_array_equal(expected.argmin(axis=1), [np.argmin(r) for r in expected])


# AI Example 058: np.einsum basics
def test_058_einsum_basics() -> None:
    rng = np.random.default_rng(4)
    m = rng.normal(size=(3, 4))
    v = rng.normal(size=4)
    np.testing.assert_allclose(np.einsum("ij,j->i", m, v), m @ v)
    np.testing.assert_allclose(np.einsum("ij,ij->i", m, m), (m * m).sum(axis=1))
    np.testing.assert_allclose(np.einsum("ij->ji", m), m.T)
    assert np.einsum("ii->", np.eye(3)) == 3.0  # trace
    # Batched matmul, the shape pattern inside attention: scores = Q K^T
    q = rng.normal(size=(2, 5, 4))
    k = rng.normal(size=(2, 6, 4))
    scores = np.einsum("bqd,bkd->bqk", q, k)
    assert scores.shape == (2, 5, 6)
    np.testing.assert_allclose(scores, q @ k.transpose(0, 2, 1), atol=1e-12)


# AI Example 059: In-place operations and out=
def test_059_inplace_ops_and_out() -> None:
    a = np.arange(5, dtype=np.float64)
    original_buffer = a.ctypes.data
    a += 1.0  # in-place: same memory
    np.multiply(a, 2.0, out=a)  # ufunc writing into an existing array
    assert a.ctypes.data == original_buffer
    np.testing.assert_allclose(a, [2, 4, 6, 8, 10])

    b = a + 1.0  # out-of-place: new allocation
    assert b.ctypes.data != a.ctypes.data

    # In-place on a view mutates the base (e.g. updating weights slices).
    weights = np.zeros(6)
    head = weights[:3]
    head += 1.0
    np.testing.assert_array_equal(weights, [1, 1, 1, 0, 0, 0])

    # In-place ops refuse unsafe dtype casts instead of truncating silently.
    ints = np.arange(3)
    with pytest.raises(TypeError):
        ints += 0.5  # type: ignore[assignment]


# AI Example 060: Views, strides and sliding windows
def test_060_views_and_strides() -> None:
    x = np.arange(12, dtype=np.float64)
    m = x.reshape(3, 4)
    assert np.shares_memory(x, m)  # reshape of contiguous data is a view
    assert m.strides == (32, 8)  # bytes to step along each axis
    t = m.T
    assert t.strides == (8, 32) and np.shares_memory(m, t)  # transpose swaps strides
    assert not t.flags["C_CONTIGUOUS"]

    evens = x[::2]
    assert evens.strides == (16,) and np.shares_memory(x, evens)
    assert not np.shares_memory(x, x.copy())
    assert not np.shares_memory(x, x[[0, 1]])  # fancy indexing copies

    m[0, 0] = 99.0  # writing through a view changes the original
    assert x[0] == 99.0

    # Sliding windows are a zero-copy view: used for n-grams / time series.
    series = np.arange(6, dtype=np.float64)
    windows = sliding_window_view(series, 3)
    assert windows.shape == (4, 3)
    assert np.shares_memory(series, windows)
    np.testing.assert_allclose(windows.mean(axis=1), [1, 2, 3, 4])

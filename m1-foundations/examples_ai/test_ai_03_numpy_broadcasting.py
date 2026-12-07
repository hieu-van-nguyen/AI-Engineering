"""NumPy broadcasting for AI/ML: shape rules, newaxis, standardizing, distances, one-hot.

AI Examples 021-030.

Run with: pytest m1-foundations/examples_ai/test_ai_03_numpy_broadcasting.py -q
"""

import numpy as np
import pytest
from numpy.typing import NDArray


# AI Example 021: Broadcasting rules, computed by hand
def broadcast_shape(a: tuple[int, ...], b: tuple[int, ...]) -> tuple[int, ...]:
    """Result shape under NumPy rules: align right; dims must match or one must be 1."""
    n = max(len(a), len(b))
    a_pad = (1,) * (n - len(a)) + a
    b_pad = (1,) * (n - len(b)) + b
    out: list[int] = []
    for da, db in zip(a_pad, b_pad, strict=True):
        if da != db and 1 not in (da, db):
            raise ValueError(f"incompatible dims {da} and {db}")
        out.append(max(da, db))
    return tuple(out)


def test_021_broadcasting_rules() -> None:
    assert broadcast_shape((32, 10), (10,)) == (32, 10)  # bias added to a batch of logits
    assert broadcast_shape((8, 1, 6), (7, 1)) == (8, 7, 6)
    # Our hand-written rule agrees with NumPy's own
    assert np.broadcast_shapes((8, 1, 6), (7, 1)) == (8, 7, 6)
    with pytest.raises(ValueError):
        broadcast_shape((3, 4), (3,))


# AI Example 022: Add a bias row vector and a column vector to a matrix
def add_bias_and_offsets(
    x: NDArray[np.float64], bias: NDArray[np.float64], offsets: NDArray[np.float64]
) -> NDArray[np.float64]:
    """x: (n, d), bias: (d,) -> one per feature, offsets: (n, 1) -> one per sample."""
    return x + bias + offsets


def test_022_row_and_column_vectors() -> None:
    x = np.zeros((3, 2))
    bias = np.array([1.0, 2.0])
    offsets = np.array([[10.0], [20.0], [30.0]])
    out = add_bias_and_offsets(x, bias, offsets)
    assert out.shape == (3, 2)
    np.testing.assert_array_equal(out, [[11, 12], [21, 22], [31, 32]])
    # A 1-D array of length 3 does NOT behave as a column: shape matters
    with pytest.raises(ValueError):
        _ = x + np.array([1.0, 2.0, 3.0])


# AI Example 023: np.newaxis to turn vectors into columns/rows
def as_column(v: NDArray[np.float64]) -> NDArray[np.float64]:
    """Reshape a (n,) vector into an (n, 1) column using np.newaxis."""
    return v[:, np.newaxis]


def test_023_newaxis() -> None:
    v = np.array([1.0, 2.0, 3.0])
    col = as_column(v)
    assert col.shape == (3, 1)
    assert v[np.newaxis, :].shape == (1, 3)
    assert np.newaxis is None  # newaxis is simply an alias for None
    table = col + v  # (3,1) + (3,) -> (3,3) multiplication-table style grid
    assert table.shape == (3, 3)
    assert table[2, 1] == 3.0 + 2.0
    # newaxis is a view, not a copy
    assert np.shares_memory(v, col)


# AI Example 024: Standardize feature columns (z-score)
def standardize(x: NDArray[np.float64]) -> NDArray[np.float64]:
    """Subtract the column mean and divide by the column std (guarding zero variance)."""
    mu = x.mean(axis=0)  # shape (d,), broadcasts over rows
    sigma = x.std(axis=0)
    sigma = np.where(sigma == 0.0, 1.0, sigma)
    return (x - mu) / sigma


def test_024_standardize_columns() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(loc=[5.0, -3.0, 100.0], scale=[1.0, 10.0, 0.5], size=(50, 3))
    z = standardize(x)
    np.testing.assert_allclose(z.mean(axis=0), 0.0, atol=1e-12)
    np.testing.assert_allclose(z.std(axis=0), 1.0, atol=1e-12)
    # A constant column maps to zeros instead of NaN
    const = np.ones((4, 1))
    np.testing.assert_array_equal(standardize(const), np.zeros((4, 1)))


# AI Example 025: Pairwise Euclidean distance matrix without loops
def pairwise_distances(x: NDArray[np.float64]) -> NDArray[np.float64]:
    """(n, d) -> (n, n) distances using (n,1,d) - (1,n,d) broadcasting (as in k-NN)."""
    diff = x[:, np.newaxis, :] - x[np.newaxis, :, :]
    return np.sqrt((diff**2).sum(axis=-1))


def test_025_pairwise_distance_matrix() -> None:
    pts = np.array([[0.0, 0.0], [3.0, 4.0], [6.0, 8.0]])
    d = pairwise_distances(pts)
    assert d.shape == (3, 3)
    np.testing.assert_allclose(d[0, 1], 5.0)
    np.testing.assert_allclose(d[0, 2], 10.0)
    np.testing.assert_allclose(np.diag(d), 0.0)  # distance to self
    np.testing.assert_allclose(d, d.T)  # symmetric
    # Matches an explicit loop on random data
    rng = np.random.default_rng(1)
    r = rng.normal(size=(6, 4))
    expected = np.array([[np.linalg.norm(a - b) for b in r] for a in r])
    np.testing.assert_allclose(pairwise_distances(r), expected)


# AI Example 026: Outer product by broadcasting
def outer_by_broadcast(a: NDArray[np.float64], b: NDArray[np.float64]) -> NDArray[np.float64]:
    """Outer product a_i * b_j built from a (n,1) column and a (m,) row."""
    return a[:, np.newaxis] * b[np.newaxis, :]


def test_026_outer_product() -> None:
    a = np.array([1.0, 2.0, 3.0])
    b = np.array([10.0, 20.0])
    out = outer_by_broadcast(a, b)
    assert out.shape == (3, 2)
    np.testing.assert_array_equal(out, np.outer(a, b))
    # A rank-1 update like this is how a single-sample gradient of a linear layer looks
    assert np.linalg.matrix_rank(out) == 1


# AI Example 027: Broadcasting errors raise ValueError
def safe_add(a: NDArray[np.float64], b: NDArray[np.float64]) -> NDArray[np.float64] | None:
    """Add two arrays, returning None if their shapes cannot broadcast."""
    try:
        return a + b
    except ValueError:
        return None


def test_027_broadcasting_error() -> None:
    a = np.ones((3, 4))
    with pytest.raises(ValueError, match="broadcast"):
        _ = a + np.ones((3,))  # trailing dims 4 vs 3 clash
    assert safe_add(a, np.ones((3,))) is None
    result = safe_add(a, np.ones((4,)))
    assert result is not None
    assert result.shape == (3, 4)
    # The usual fix: add an axis so the (3,) vector is a column
    np.testing.assert_array_equal(a + np.ones(3)[:, np.newaxis], np.full((3, 4), 2.0))


# AI Example 028: keepdims keeps reductions broadcast-friendly
def center_rows(x: NDArray[np.float64]) -> NDArray[np.float64]:
    """Subtract each row's mean. keepdims=True gives (n,1) which broadcasts against (n,d)."""
    return x - x.mean(axis=1, keepdims=True)


def test_028_keepdims() -> None:
    x = np.array([[1.0, 2.0, 3.0], [10.0, 20.0, 30.0]])
    assert x.mean(axis=1).shape == (2,)
    assert x.mean(axis=1, keepdims=True).shape == (2, 1)
    np.testing.assert_allclose(center_rows(x).mean(axis=1), 0.0, atol=1e-12)
    # Without keepdims the (2,) mean would mis-align against (2, 3)
    with pytest.raises(ValueError):
        _ = x - x.mean(axis=1)


# AI Example 029: One-hot encoding via broadcasting comparison
def one_hot(labels: NDArray[np.int64], num_classes: int) -> NDArray[np.float64]:
    """(n,) integer labels -> (n, num_classes) one-hot matrix."""
    return (labels[:, np.newaxis] == np.arange(num_classes)[np.newaxis, :]).astype(np.float64)


def test_029_one_hot_encoding() -> None:
    labels = np.array([2, 0, 1, 2], dtype=np.int64)
    oh = one_hot(labels, 3)
    assert oh.shape == (4, 3)
    np.testing.assert_array_equal(oh.sum(axis=1), 1.0)  # exactly one 1 per row
    np.testing.assert_array_equal(oh.argmax(axis=1), labels)  # round-trips
    np.testing.assert_array_equal(oh, np.eye(3)[labels])  # same as indexing an identity


# AI Example 030: Normalising rows to unit length or to probabilities
def normalize_rows(x: NDArray[np.float64]) -> NDArray[np.float64]:
    """Scale each row to unit L2 norm, as done for cosine-similarity embeddings."""
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    safe = np.where(norms == 0.0, 1.0, norms)  # avoid divide-by-zero warnings
    return x / safe


def test_030_normalise_rows() -> None:
    x = np.array([[3.0, 4.0], [0.0, 0.0], [1.0, 1.0]])
    n = normalize_rows(x)
    np.testing.assert_allclose(np.linalg.norm(n[[0, 2]], axis=1), 1.0)
    np.testing.assert_array_equal(n[1], [0.0, 0.0])  # zero row stays zero
    np.testing.assert_allclose(n[0], [0.6, 0.8])
    # Row sums to 1 gives a probability distribution per row
    counts = np.array([[1.0, 3.0], [2.0, 2.0]])
    probs = counts / counts.sum(axis=1, keepdims=True)
    np.testing.assert_allclose(probs.sum(axis=1), 1.0)

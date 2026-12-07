"""NumPy indexing for AI/ML: slicing, fancy indexing, masks, top-k, sorting, unique, clip.

AI Examples 011-020.

Run with: pytest m1-foundations/examples_ai/test_ai_02_numpy_indexing.py -q
"""

import numpy as np
import pytest
from numpy.typing import NDArray


# AI Example 011: Slicing a dataset into train/validation splits (views, not copies)
def split_train_val(
    x: NDArray[np.float64], n_train: int
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Split samples (axis 0) into a train block and a validation block."""
    return x[:n_train], x[n_train:]


def test_011_slicing_train_val_split() -> None:
    x = np.arange(20, dtype=np.float64).reshape(10, 2)
    train, val = split_train_val(x, 8)
    assert train.shape == (8, 2)
    assert val.shape == (2, 2)
    # Basic slices are views: no data is copied
    assert np.shares_memory(x, train)
    train[0, 0] = -1.0
    assert x[0, 0] == -1.0
    # Step slicing: every other sample
    np.testing.assert_array_equal(x[::2, 0], [-1.0, 4, 8, 12, 16])


# AI Example 012: Negative indices for last token / last timestep
def last_timestep(seq: NDArray[np.float64]) -> NDArray[np.float64]:
    """Return the final timestep of a (time, features) sequence."""
    return seq[-1]


def test_012_negative_indexing() -> None:
    seq = np.arange(12, dtype=np.float64).reshape(4, 3)  # 4 timesteps, 3 features
    np.testing.assert_array_equal(last_timestep(seq), [9, 10, 11])
    assert seq[-1, -1] == 11
    np.testing.assert_array_equal(seq[-2:, 0], [6, 9])  # last two timesteps
    np.testing.assert_array_equal(seq[::-1, 0], [9, 6, 3, 0])  # reversed in time


# AI Example 013: Fancy indexing to gather rows (mini-batch / embedding lookup)
def embedding_lookup(table: NDArray[np.float64], token_ids: NDArray[np.int64]) -> NDArray[np.float64]:
    """Look up embedding vectors for token ids: the core of an embedding layer."""
    return table[token_ids]


def test_013_fancy_indexing_embedding_lookup() -> None:
    table = np.arange(15, dtype=np.float64).reshape(5, 3)  # vocab=5, dim=3
    ids = np.array([[4, 0, 4], [1, 1, 2]], dtype=np.int64)  # batch of 2 sequences
    out = embedding_lookup(table, ids)
    assert out.shape == (2, 3, 3)  # index shape + embedding dim
    np.testing.assert_array_equal(out[0, 0], table[4])
    np.testing.assert_array_equal(out[0, 2], table[4])  # repeats are allowed
    # Fancy indexing copies
    assert not np.shares_memory(table, out)
    out[0, 0, 0] = -99.0
    assert table[4, 0] == 12.0


# AI Example 014: Boolean-mask assignment to clean outliers
def cap_outliers(x: NDArray[np.float64], limit: float) -> NDArray[np.float64]:
    """Return a copy of x with absolute values above `limit` replaced by +/- limit."""
    out = x.copy()
    out[out > limit] = limit
    out[out < -limit] = -limit
    return out


def test_014_boolean_mask_assignment() -> None:
    x = np.array([-10.0, -1.0, 0.5, 3.0, 50.0])
    out = cap_outliers(x, 5.0)
    np.testing.assert_array_equal(out, [-5.0, -1.0, 0.5, 3.0, 5.0])
    assert x[0] == -10.0  # original is untouched because we copied
    # Mask assignment with an array of values: sizes must match the number of True entries
    y = np.zeros(5)
    y[np.array([True, False, True, False, True])] = [7.0, 8.0, 9.0]
    np.testing.assert_array_equal(y, [7, 0, 8, 0, 9])


# AI Example 015: np.ix_ to pick a sub-matrix (rows x columns)
def submatrix(m: NDArray[np.float64], rows: list[int], cols: list[int]) -> NDArray[np.float64]:
    """Select the cross product of rows and columns, e.g. a block of a similarity matrix."""
    return m[np.ix_(rows, cols)]


def test_015_ix_submatrix() -> None:
    m = np.arange(16, dtype=np.float64).reshape(4, 4)
    sub = submatrix(m, [0, 2], [1, 3])
    np.testing.assert_array_equal(sub, [[1, 3], [9, 11]])
    # Without ix_, two index lists pair up elementwise (a common pitfall)
    paired = m[[0, 2], [1, 3]]
    np.testing.assert_array_equal(paired, [1, 11])
    assert sub.shape == (2, 2)
    assert paired.shape == (2,)


# AI Example 016: take and put for flat / axis-wise gather and scatter
def pick_labels_probs(probs: NDArray[np.float64], labels: NDArray[np.int64]) -> NDArray[np.float64]:
    """Probability the model assigned to the true label of each sample."""
    return np.take_along_axis(probs, labels[:, None], axis=1)[:, 0]


def test_016_take_put() -> None:
    a = np.array([10.0, 20.0, 30.0, 40.0])
    np.testing.assert_array_equal(np.take(a, [3, 0]), [40, 10])
    # np.take with mode="clip" clamps out-of-range indices instead of raising
    np.testing.assert_array_equal(np.take(a, [1, 99], mode="clip"), [20, 40])
    b = np.zeros(4)
    np.put(b, [0, 2], [1.0, 2.0])  # put writes into the flattened array in place
    np.testing.assert_array_equal(b, [1, 0, 2, 0])
    # Picking the true-class probability, used in cross-entropy loss
    probs = np.array([[0.7, 0.3], [0.1, 0.9], [0.5, 0.5]])
    labels = np.array([0, 1, 1], dtype=np.int64)
    np.testing.assert_allclose(pick_labels_probs(probs, labels), [0.7, 0.9, 0.5])


# AI Example 017: argmax, argsort and top-k predictions
def top_k(scores: NDArray[np.float64], k: int) -> NDArray[np.int64]:
    """Indices of the k largest scores, best first."""
    order = np.argsort(scores)[::-1]
    return order[:k].astype(np.int64)


def test_017_argmax_argsort_topk() -> None:
    logits = np.array([0.1, 2.5, -1.0, 2.0, 0.3])
    assert int(np.argmax(logits)) == 1  # predicted class
    np.testing.assert_array_equal(top_k(logits, 3), [1, 3, 4])
    # Batched argmax along the class axis
    batch = np.array([[0.1, 0.9], [0.8, 0.2], [0.4, 0.6]])
    np.testing.assert_array_equal(batch.argmax(axis=1), [1, 0, 1])
    # Top-1 accuracy
    labels = np.array([1, 0, 0])
    assert (batch.argmax(axis=1) == labels).mean() == pytest.approx(2 / 3)


# AI Example 018: Sorting along different axes
def sort_rows_desc(x: NDArray[np.float64]) -> NDArray[np.float64]:
    """Sort each row from largest to smallest."""
    return -np.sort(-x, axis=1)


def test_018_sort_along_axes() -> None:
    x = np.array([[3.0, 1.0, 2.0], [9.0, 7.0, 8.0]])
    np.testing.assert_array_equal(np.sort(x, axis=1), [[1, 2, 3], [7, 8, 9]])
    np.testing.assert_array_equal(np.sort(x, axis=0), [[3, 1, 2], [9, 7, 8]])  # already sorted
    np.testing.assert_array_equal(sort_rows_desc(x), [[3, 2, 1], [9, 8, 7]])
    # np.sort returns a copy, ndarray.sort works in place
    y = x.copy()
    y.sort(axis=1)
    np.testing.assert_array_equal(y, np.sort(x, axis=1))
    assert x[0, 0] == 3.0
    # argsort along an axis gives the permutation per row
    np.testing.assert_array_equal(np.argsort(x, axis=1), [[1, 2, 0], [1, 2, 0]])


# AI Example 019: np.unique with counts for class balance
def class_distribution(labels: NDArray[np.int64]) -> dict[int, int]:
    """Count samples per class label."""
    classes, counts = np.unique(labels, return_counts=True)
    return {int(c): int(n) for c, n in zip(classes, counts, strict=True)}


def test_019_unique_with_counts() -> None:
    labels = np.array([2, 0, 2, 1, 2, 0], dtype=np.int64)
    dist = class_distribution(labels)
    assert dist == {0: 2, 1: 1, 2: 3}
    assert sum(dist.values()) == labels.size
    # return_inverse maps every sample to its class position: a cheap label encoder
    classes, inverse = np.unique(np.array(["cat", "dog", "cat", "bird"]), return_inverse=True)
    assert list(classes) == ["bird", "cat", "dog"]  # sorted order
    np.testing.assert_array_equal(inverse, [1, 2, 1, 0])


# AI Example 020: np.clip for gradient clipping and probability safety
def clip_gradients(grad: NDArray[np.float64], max_value: float) -> NDArray[np.float64]:
    """Element-wise gradient clipping to [-max_value, max_value]."""
    return np.clip(grad, -max_value, max_value)


def test_020_clip() -> None:
    g = np.array([-100.0, -0.5, 0.0, 0.5, 100.0])
    c = clip_gradients(g, 1.0)
    np.testing.assert_array_equal(c, [-1.0, -0.5, 0.0, 0.5, 1.0])
    assert np.abs(c).max() <= 1.0
    # Clipping probabilities away from 0 keeps log() finite in cross-entropy
    p = np.clip(np.array([0.0, 0.5, 1.0]), 1e-7, 1 - 1e-7)
    assert np.isfinite(np.log(p)).all()

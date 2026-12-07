"""NumPy array fundamentals for AI/ML: creation, dtypes, shapes, views, casting, masks.

AI Examples 001-010.

Run with: pytest m1-foundations/examples_ai/test_ai_01_numpy_arrays.py -q
"""

import numpy as np
import pytest
from numpy.typing import NDArray


# AI Example 001: Build a feature matrix from nested Python lists
def make_feature_matrix(rows: list[list[float]]) -> NDArray[np.float64]:
    """Turn a list of samples (each a list of features) into an (n_samples, n_features) array."""
    return np.array(rows, dtype=np.float64)


def test_001_array_creation_from_lists() -> None:
    x = make_feature_matrix([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
    assert isinstance(x, np.ndarray)
    assert x.shape == (2, 3)  # (samples, features) is the ML convention
    assert x[1, 2] == 6.0
    # np.array copies the input: mutating the array leaves the list alone
    source = [1.0, 2.0]
    arr = np.array(source)
    arr[0] = 99.0
    assert source == [1.0, 2.0]


# AI Example 002: dtype choice (float32 vs float64) and memory footprint
def bytes_for(n: int, dtype: type[np.generic]) -> int:
    """Memory needed by a zero vector of n elements of the given dtype."""
    return int(np.zeros(n, dtype=dtype).nbytes)


def test_002_dtype_memory_footprint() -> None:
    # Deep learning defaults to float32: half the memory of NumPy's float64 default
    assert np.zeros(3).dtype == np.float64
    assert bytes_for(1000, np.float64) == 8000
    assert bytes_for(1000, np.float32) == 4000
    assert bytes_for(1000, np.float16) == 2000
    assert np.array([1, 2, 3]).dtype.kind == "i"  # ints stay ints unless told otherwise


# AI Example 003: shape, ndim and size of a batch of images
def describe(a: NDArray[np.float64]) -> tuple[tuple[int, ...], int, int]:
    """Return (shape, ndim, size) for an array."""
    return a.shape, a.ndim, a.size


def test_003_shape_ndim_size() -> None:
    # A batch of 4 RGB images, 8x8 pixels, channels-last: (N, H, W, C)
    batch = np.zeros((4, 8, 8, 3))
    shape, ndim, size = describe(batch)
    assert shape == (4, 8, 8, 3)
    assert ndim == 4
    assert size == 4 * 8 * 8 * 3
    assert len(batch) == 4  # len() is only the first axis


# AI Example 004: reshape/ravel return views, flatten returns a copy
def flatten_images(batch: NDArray[np.float64]) -> NDArray[np.float64]:
    """Flatten each image in a batch into a feature vector, keeping the batch axis."""
    return batch.reshape(batch.shape[0], -1)  # -1 means "infer this dimension"


def test_004_reshape_ravel_flatten_view_vs_copy() -> None:
    batch = np.arange(2 * 3 * 4, dtype=np.float64).reshape(2, 3, 4)
    flat = flatten_images(batch)
    assert flat.shape == (2, 12)

    # reshape and ravel give views on contiguous data: they share memory
    assert np.shares_memory(batch, flat)
    assert np.shares_memory(batch, batch.ravel())
    # flatten always copies
    copied = batch.flatten()
    assert not np.shares_memory(batch, copied)

    # Writing through the view changes the original; the copy is unaffected
    flat[0, 0] = -1.0
    assert batch[0, 0, 0] == -1.0
    assert copied[0] == 0.0


# AI Example 005: arange, linspace, zeros, ones, eye
def init_helpers(n: int) -> dict[str, NDArray[np.float64]]:
    """Common array initialisers used for weights, biases and labels."""
    return {
        "steps": np.arange(n, dtype=np.float64),
        "grid": np.linspace(0.0, 1.0, num=n),
        "bias": np.zeros(n),
        "ones": np.ones(n),
        "identity": np.eye(n),
    }


def test_005_arange_linspace_zeros_ones_eye() -> None:
    h = init_helpers(5)
    np.testing.assert_array_equal(h["steps"], [0, 1, 2, 3, 4])  # arange excludes the stop
    np.testing.assert_allclose(h["grid"], [0.0, 0.25, 0.5, 0.75, 1.0])  # linspace includes it
    assert h["bias"].sum() == 0.0
    assert h["ones"].sum() == 5.0
    assert h["identity"].shape == (5, 5)
    assert np.trace(h["identity"]) == 5.0
    # Rows of eye(n) are one-hot vectors
    np.testing.assert_array_equal(h["identity"][2], [0, 0, 1, 0, 0])


# AI Example 006: concatenate vs stack when combining batches
def combine_batches(
    a: NDArray[np.float64], b: NDArray[np.float64]
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Return (concatenated along existing axis 0, stacked along a new axis 0)."""
    return np.concatenate([a, b], axis=0), np.stack([a, b], axis=0)


def test_006_concatenate_and_stack() -> None:
    a = np.ones((2, 3))
    b = np.zeros((2, 3))
    cat, stk = combine_batches(a, b)
    assert cat.shape == (4, 3)  # more samples on the same axis
    assert stk.shape == (2, 2, 3)  # a new leading axis appears
    np.testing.assert_array_equal(stk[1], b)
    # Appending a bias column of ones to features: the classic "bias trick"
    with_bias = np.concatenate([a, np.ones((2, 1))], axis=1)
    assert with_bias.shape == (2, 4)
    # Mismatched shapes cannot be stacked
    with pytest.raises(ValueError):
        np.stack([a, np.ones((3, 3))])


# AI Example 007: astype and safe casting of labels and pixels
def normalize_pixels(img: NDArray[np.uint8]) -> NDArray[np.float32]:
    """Scale uint8 pixels in [0, 255] to float32 in [0, 1]."""
    return img.astype(np.float32) / np.float32(255.0)


def test_007_astype_and_casting() -> None:
    img = np.array([[0, 128, 255]], dtype=np.uint8)
    out = normalize_pixels(img)
    assert out.dtype == np.float32
    np.testing.assert_allclose(out, [[0.0, 128 / 255, 1.0]], rtol=1e-6)
    # astype returns a new array; the original dtype is untouched
    assert img.dtype == np.uint8
    # Float to int truncates toward zero, it does not round
    np.testing.assert_array_equal(np.array([1.9, -1.9]).astype(np.int64), [1, -1])
    # Rounding is explicit
    np.testing.assert_array_equal(np.rint(np.array([1.5, 2.5, 1.4])).astype(np.int64), [2, 2, 1])
    # casting="safe" refuses lossy conversions
    with pytest.raises(TypeError):
        np.array([1.5]).astype(np.int32, casting="safe")


# AI Example 008: What an axis means in reductions
def column_and_row_means(x: NDArray[np.float64]) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Per-feature mean (axis=0 collapses samples) and per-sample mean (axis=1 collapses features)."""
    return x.mean(axis=0), x.mean(axis=1)


def test_008_axis_meaning() -> None:
    x = np.array([[1.0, 2.0, 3.0], [3.0, 4.0, 9.0]])  # 2 samples, 3 features
    per_feature, per_sample = column_and_row_means(x)
    assert per_feature.shape == (3,)  # the axis you reduce disappears
    assert per_sample.shape == (2,)
    np.testing.assert_allclose(per_feature, [2.0, 3.0, 6.0])
    np.testing.assert_allclose(per_sample, [2.0, 16 / 3])
    assert x.sum() == x.sum(axis=0).sum()  # axis=None reduces everything


# AI Example 009: np.where for ReLU and conditional selection
def relu(x: NDArray[np.float64]) -> NDArray[np.float64]:
    """ReLU activation: keep positives, replace negatives with 0."""
    return np.where(x > 0, x, 0.0)


def test_009_np_where_relu() -> None:
    x = np.array([-2.0, -0.5, 0.0, 1.5, 3.0])
    y = relu(x)
    np.testing.assert_array_equal(y, [0.0, 0.0, 0.0, 1.5, 3.0])
    assert (y >= 0).all()
    # Single-argument where returns the indices of True entries
    (idx,) = np.where(x > 0)
    np.testing.assert_array_equal(idx, [3, 4])
    # Equivalent to np.maximum
    np.testing.assert_array_equal(y, np.maximum(x, 0.0))


# AI Example 010: Boolean masks to filter predictions by confidence
def confident_predictions(
    probs: NDArray[np.float64], threshold: float
) -> NDArray[np.float64]:
    """Keep only rows whose top class probability is at least `threshold`."""
    mask = probs.max(axis=1) >= threshold
    return probs[mask]


def test_010_boolean_mask_filtering() -> None:
    probs = np.array([[0.9, 0.1], [0.55, 0.45], [0.2, 0.8], [0.5, 0.5]])
    kept = confident_predictions(probs, 0.75)
    assert kept.shape == (2, 2)
    np.testing.assert_allclose(kept[:, 0], [0.9, 0.2])
    mask = probs.max(axis=1) >= 0.75
    assert mask.dtype == np.bool_
    assert mask.sum() == 2  # True counts as 1
    # Combine masks with & and |, never `and`/`or`
    both = (probs[:, 0] > 0.5) & (probs[:, 1] < 0.5)
    np.testing.assert_array_equal(both, [True, True, False, False])
    # Boolean indexing copies
    assert not np.shares_memory(probs, kept)

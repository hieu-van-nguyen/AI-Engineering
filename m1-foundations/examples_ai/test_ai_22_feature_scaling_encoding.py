"""Feature scaling and encoding: min-max, standardization, robust scaling, one-hot, binning, polynomials.

AI Examples 211-220.

Run with: pytest m1-foundations/examples_ai/test_ai_22_feature_scaling_encoding.py -q
"""

import numpy as np
import pytest
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int64]


# AI Example 211: Min-max scaling to [0, 1]
def min_max_scale(x: FloatArray) -> FloatArray:
    """Scale each column to [0, 1]: (x - min) / (max - min)."""
    lo = x.min(axis=0)
    hi = x.max(axis=0)
    return (x - lo) / (hi - lo)


def test_211_min_max_scaling() -> None:
    x = np.array([[1.0, 100.0], [2.0, 200.0], [3.0, 400.0]])
    scaled = min_max_scale(x)
    np.testing.assert_allclose(scaled.min(axis=0), [0.0, 0.0])
    np.testing.assert_allclose(scaled.max(axis=0), [1.0, 1.0])
    np.testing.assert_allclose(scaled[:, 1], [0.0, 1 / 3, 1.0])
    # Distance-based models (k-NN, SVM) need features on comparable scales
    assert scaled.shape == x.shape


# AI Example 212: Standardization fitted on train, applied to test
def fit_standardizer(train: FloatArray) -> tuple[FloatArray, FloatArray]:
    """Learn per-column mean and std from the TRAINING data only."""
    return train.mean(axis=0), train.std(axis=0)


def apply_standardizer(x: FloatArray, mean: FloatArray, std: FloatArray) -> FloatArray:
    return (x - mean) / std


def test_212_standardize_fit_on_train_only() -> None:
    rng = np.random.default_rng(0)
    train = rng.normal(loc=10.0, scale=2.0, size=(200, 3))
    test = rng.normal(loc=10.0, scale=2.0, size=(50, 3))
    mean, std = fit_standardizer(train)
    train_z = apply_standardizer(train, mean, std)
    test_z = apply_standardizer(test, mean, std)
    np.testing.assert_allclose(train_z.mean(axis=0), 0.0, atol=1e-12)
    np.testing.assert_allclose(train_z.std(axis=0), 1.0)
    # Test data reuses TRAIN statistics, so it is only approximately standardized.
    # Re-fitting on test would leak information and change what the model sees.
    assert not np.allclose(test_z.mean(axis=0), 0.0, atol=1e-12)
    np.testing.assert_allclose(test_z, (test - train.mean(axis=0)) / train.std(axis=0))


# AI Example 213: Robust scaling with median and IQR
def robust_scale(x: FloatArray) -> FloatArray:
    """(x - median) / IQR: barely affected by outliers, unlike mean/std."""
    q1, med, q3 = np.percentile(x, [25, 50, 75], axis=0)
    return (x - med) / (q3 - q1)


def test_213_robust_scaling_resists_outliers() -> None:
    clean = np.arange(1.0, 10.0).reshape(-1, 1)  # 1..9
    with_outlier = np.vstack([clean, [[1000.0]]])
    # The bulk of the data is almost unchanged by robust scaling...
    robust = robust_scale(with_outlier)[:9, 0]
    assert robust.max() - robust.min() > 1.0
    # ...whereas standardization squashes it into a tiny range
    z = ((with_outlier - with_outlier.mean()) / with_outlier.std())[:9, 0]
    assert z.max() - z.min() < 0.5
    # The median maps to 0 by construction
    np.testing.assert_allclose(np.median(robust_scale(clean)), 0.0, atol=1e-12)


# AI Example 214: Scaler class with fit / transform / inverse_transform
class StandardScaler:
    """Minimal scikit-learn-style transformer."""

    def __init__(self) -> None:
        self.mean_: FloatArray | None = None
        self.scale_: FloatArray | None = None

    def fit(self, x: FloatArray) -> "StandardScaler":
        self.mean_ = x.mean(axis=0)
        self.scale_ = x.std(axis=0)
        return self

    def transform(self, x: FloatArray) -> FloatArray:
        if self.mean_ is None or self.scale_ is None:
            raise RuntimeError("call fit() before transform()")
        return (x - self.mean_) / self.scale_

    def inverse_transform(self, z: FloatArray) -> FloatArray:
        if self.mean_ is None or self.scale_ is None:
            raise RuntimeError("call fit() before inverse_transform()")
        return z * self.scale_ + self.mean_


def test_214_scaler_fit_transform_inverse() -> None:
    rng = np.random.default_rng(1)
    x = rng.normal(5.0, 3.0, size=(30, 4))
    scaler = StandardScaler().fit(x)  # fit returns self so calls can be chained
    z = scaler.transform(x)
    np.testing.assert_allclose(scaler.inverse_transform(z), x)  # round trip
    # Inverse transform maps model outputs (e.g. scaled targets) back to real units
    assert z.shape == x.shape
    with pytest.raises(RuntimeError, match="fit"):
        StandardScaler().transform(x)


# AI Example 215: Constant column handled without divide-by-zero
def safe_standardize(x: FloatArray) -> FloatArray:
    """Standardize, treating zero-variance columns as scale 1 (they become all zeros)."""
    std = x.std(axis=0)
    safe_std = np.where(std == 0.0, 1.0, std)
    return (x - x.mean(axis=0)) / safe_std


def test_215_constant_column_no_divide_by_zero() -> None:
    x = np.array([[1.0, 7.0], [2.0, 7.0], [3.0, 7.0]])
    # Naive division would give nan (0/0) and emit a RuntimeWarning (an error under -W error)
    z = safe_standardize(x)
    assert np.all(np.isfinite(z))
    np.testing.assert_allclose(z[:, 1], 0.0)  # constant feature carries no information
    np.testing.assert_allclose(z[:, 0].std(), 1.0)


# AI Example 216: One-hot encoder with unknown category handling
class OneHotEncoder:
    """Encode string categories as one-hot rows; unseen categories become all zeros."""

    def __init__(self) -> None:
        self.categories_: list[str] = []

    def fit(self, values: list[str]) -> "OneHotEncoder":
        self.categories_ = sorted(set(values))
        return self

    def transform(self, values: list[str]) -> FloatArray:
        out = np.zeros((len(values), len(self.categories_)))
        index = {c: i for i, c in enumerate(self.categories_)}
        for row, v in enumerate(values):
            if v in index:  # unknown categories at inference time must not crash
                out[row, index[v]] = 1.0
        return out


def test_216_one_hot_with_unknown_category() -> None:
    enc = OneHotEncoder().fit(["red", "green", "blue", "green"])
    assert enc.categories_ == ["blue", "green", "red"]
    encoded = enc.transform(["green", "red", "purple"])
    np.testing.assert_array_equal(
        encoded, [[0, 1, 0], [0, 0, 1], [0, 0, 0]]  # purple was never seen in training
    )
    # Known categories give exactly one 1 per row
    assert enc.transform(["blue", "red"]).sum(axis=1).tolist() == [1.0, 1.0]


# AI Example 217: Ordinal encoding
def ordinal_encode(values: list[str], order: list[str]) -> IntArray:
    """Map ordered categories (e.g. sizes) to integers that preserve their ranking."""
    rank = {c: i for i, c in enumerate(order)}
    return np.array([rank[v] for v in values], dtype=np.int64)


def test_217_ordinal_encoding() -> None:
    order = ["small", "medium", "large"]
    codes = ordinal_encode(["large", "small", "medium", "small"], order)
    np.testing.assert_array_equal(codes, [2, 0, 1, 0])
    # Ordering is preserved so "<" comparisons make sense for the model
    assert codes[0] > codes[2] > codes[1]
    # An unknown label is an error rather than a silent wrong number
    with pytest.raises(KeyError):
        ordinal_encode(["huge"], order)


# AI Example 218: Target-free binning with np.digitize
def bin_ages(ages: FloatArray, edges: list[float]) -> IntArray:
    """Bucket a continuous feature using fixed edges (no label information used)."""
    return np.digitize(ages, edges).astype(np.int64)


def test_218_binning_with_digitize() -> None:
    ages = np.array([5.0, 17.9, 18.0, 40.0, 64.9, 65.0, 99.0])
    bins = bin_ages(ages, edges=[18.0, 65.0])
    # Bin 0: <18, bin 1: 18 <= age < 65, bin 2: >= 65 (left edge is inclusive)
    np.testing.assert_array_equal(bins, [0, 0, 1, 1, 1, 2, 2])
    assert bins.min() == 0
    assert bins.max() == 2


# AI Example 219: log1p transform for skewed features
def log_transform(x: FloatArray) -> FloatArray:
    """log(1 + x) compresses heavy right tails and is defined at x = 0."""
    return np.log1p(x)


def test_219_log1p_transform() -> None:
    x = np.array([0.0, 9.0, 99.0, 9999.0])  # e.g. income or purchase counts
    y = log_transform(x)
    np.testing.assert_allclose(y, np.log([1.0, 10.0, 100.0, 10000.0]))
    assert y[0] == 0.0  # plain np.log(0) would give -inf and a warning
    # Dynamic range shrinks from 10^4 to about 9.2
    assert y.max() < 10.0
    np.testing.assert_allclose(np.expm1(y), x, atol=1e-9)  # exactly invertible


# AI Example 220: Polynomial features by hand
def polynomial_features(x: FloatArray, degree: int) -> FloatArray:
    """Expand a 1-D feature into columns [x, x^2, ..., x^degree]."""
    return np.stack([x**d for d in range(1, degree + 1)], axis=1)


def test_220_polynomial_features() -> None:
    x = np.array([1.0, 2.0, 3.0])
    feats = polynomial_features(x, 3)
    assert feats.shape == (3, 3)
    np.testing.assert_array_equal(feats, [[1, 1, 1], [2, 4, 8], [3, 9, 27]])
    # Linear models become non-linear in x by fitting on these columns
    design = np.hstack([np.ones((3, 1)), polynomial_features(x, 2)])
    weights = np.array([1.0, 2.0, 3.0])  # y = 1 + 2x + 3x^2
    np.testing.assert_allclose(design @ weights, [6.0, 17.0, 34.0])

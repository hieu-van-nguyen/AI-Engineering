"""NumPy statistics for AI/ML: moments, quantiles, cumulative ops, correlation, histograms.

AI Examples 031-040.

Run with: pytest m1-foundations/examples_ai/test_ai_04_numpy_stats.py -q
"""

import numpy as np
import pytest
from numpy.typing import NDArray


# AI Example 031: mean, std and var, and the ddof choice
def mean_var_std(x: NDArray[np.float64], ddof: int = 0) -> tuple[float, float, float]:
    """Return (mean, variance, std). ddof=1 gives the unbiased sample estimate."""
    return float(x.mean()), float(x.var(ddof=ddof)), float(x.std(ddof=ddof))


def test_031_mean_std_var_ddof() -> None:
    x = np.array([2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0])
    mean, var, std = mean_var_std(x)
    assert mean == pytest.approx(5.0)
    assert var == pytest.approx(4.0)  # population variance (divides by n)
    assert std == pytest.approx(2.0)
    _, svar, _ = mean_var_std(x, ddof=1)
    assert svar == pytest.approx(32.0 / 7.0)  # sample variance (divides by n-1)
    assert svar > var
    # NumPy defaults to ddof=0, pandas defaults to ddof=1: a classic source of mismatch
    assert np.var(x) == var


# AI Example 032: median and percentile resist outliers
def robust_summary(x: NDArray[np.float64]) -> dict[str, float]:
    """Median and inter-quartile range, robust to outliers in latency/feature data."""
    q1, med, q3 = np.percentile(x, [25, 50, 75])
    return {"median": float(med), "iqr": float(q3 - q1)}


def test_032_median_percentile() -> None:
    clean = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    dirty = np.array([1.0, 2.0, 3.0, 4.0, 1000.0])
    assert np.median(clean) == np.median(dirty) == 3.0  # median ignores the outlier
    assert dirty.mean() > 100  # the mean does not
    s = robust_summary(clean)
    assert s == {"median": 3.0, "iqr": 2.0}
    assert np.percentile(clean, 0) == 1.0
    assert np.percentile(clean, 100) == 5.0
    assert np.percentile(clean, 90) == pytest.approx(4.6)  # linear interpolation


# AI Example 033: cumsum and cumprod
def discounted_returns(rewards: NDArray[np.float64], gamma: float) -> NDArray[np.float64]:
    """Reinforcement-learning discounted return G_t = sum_k gamma^k * r_{t+k}."""
    out = np.zeros_like(rewards)
    running = 0.0
    for t in range(len(rewards) - 1, -1, -1):  # bounded by len(rewards)
        running = rewards[t] + gamma * running
        out[t] = running
    return out


def test_033_cumsum_cumprod() -> None:
    x = np.array([1.0, 2.0, 3.0, 4.0])
    np.testing.assert_array_equal(np.cumsum(x), [1, 3, 6, 10])
    np.testing.assert_array_equal(np.cumprod(x), [1, 2, 6, 24])
    # cumsum of a probability vector gives a CDF that ends at 1
    p = np.array([0.1, 0.2, 0.3, 0.4])
    np.testing.assert_allclose(np.cumsum(p)[-1], 1.0)
    # Discounted returns: gamma=0.5 on [1,1,1] -> [1.75, 1.5, 1.0]
    np.testing.assert_allclose(discounted_returns(np.ones(3), 0.5), [1.75, 1.5, 1.0])
    # The same quantity via cumprod of discount factors
    gamma = 0.5
    r = np.array([1.0, 1.0, 1.0])
    first = float((r * gamma ** np.arange(3)).sum())
    assert first == pytest.approx(1.75)


# AI Example 034: min, max and ptp (range) for min-max scaling
def min_max_scale(x: NDArray[np.float64]) -> NDArray[np.float64]:
    """Scale each column to [0, 1] using (x - min) / (max - min)."""
    lo = x.min(axis=0)
    span = np.ptp(x, axis=0)
    span = np.where(span == 0.0, 1.0, span)
    return (x - lo) / span


def test_034_min_max_ptp() -> None:
    x = np.array([[1.0, 10.0], [3.0, 10.0], [5.0, 10.0]])
    np.testing.assert_array_equal(np.ptp(x, axis=0), [4.0, 0.0])  # ptp = max - min
    np.testing.assert_array_equal(x.max(axis=0) - x.min(axis=0), np.ptp(x, axis=0))
    scaled = min_max_scale(x)
    np.testing.assert_allclose(scaled[:, 0], [0.0, 0.5, 1.0])
    np.testing.assert_array_equal(scaled[:, 1], 0.0)  # constant column is safe
    assert scaled.min() >= 0.0 and scaled.max() <= 1.0


# AI Example 035: Correlation between features with corrcoef
def feature_label_correlation(x: NDArray[np.float64], y: NDArray[np.float64]) -> float:
    """Pearson correlation between one feature and a target."""
    return float(np.corrcoef(x, y)[0, 1])


def test_035_corrcoef() -> None:
    rng = np.random.default_rng(3)
    x = rng.normal(size=200)
    assert feature_label_correlation(x, 2.0 * x + 1.0) == pytest.approx(1.0)
    assert feature_label_correlation(x, -3.0 * x) == pytest.approx(-1.0)
    noise = rng.normal(size=200)
    assert abs(feature_label_correlation(x, noise)) < 0.2  # independent: near 0
    # Matrix form: rows are variables by default
    data = np.vstack([x, 2 * x, noise])
    c = np.corrcoef(data)
    assert c.shape == (3, 3)
    np.testing.assert_allclose(np.diag(c), 1.0)
    np.testing.assert_allclose(c, c.T)


# AI Example 036: Covariance matrix (the input to PCA)
def covariance_matrix(x: NDArray[np.float64]) -> NDArray[np.float64]:
    """Sample covariance of (n_samples, n_features) data: shape (d, d)."""
    return np.cov(x, rowvar=False)  # rowvar=False: columns are variables


def test_036_covariance() -> None:
    rng = np.random.default_rng(4)
    x = rng.normal(size=(100, 3))
    c = covariance_matrix(x)
    assert c.shape == (3, 3)
    np.testing.assert_allclose(c, c.T)  # symmetric
    # Diagonal holds the per-feature sample variances
    np.testing.assert_allclose(np.diag(c), x.var(axis=0, ddof=1))
    # Manual formula (X - mu)^T (X - mu) / (n - 1)
    xc = x - x.mean(axis=0)
    np.testing.assert_allclose(c, xc.T @ xc / (len(x) - 1))
    # Covariance matrices are positive semi-definite: eigenvalues >= 0 (up to rounding)
    assert np.linalg.eigvalsh(c).min() > -1e-12


# AI Example 037: Histogram for inspecting a distribution
def histogram_counts(x: NDArray[np.float64], bins: int, lo: float, hi: float) -> NDArray[np.int64]:
    """Counts per equal-width bin in [lo, hi]."""
    counts, _ = np.histogram(x, bins=bins, range=(lo, hi))
    return counts.astype(np.int64)


def test_037_histogram() -> None:
    x = np.array([0.1, 0.2, 0.4, 0.6, 0.9, 1.0])
    counts = histogram_counts(x, 2, 0.0, 1.0)
    np.testing.assert_array_equal(counts, [3, 3])  # last bin includes the right edge
    assert counts.sum() == x.size
    c, edges = np.histogram(x, bins=4, range=(0.0, 1.0))
    assert len(edges) == len(c) + 1  # n bins -> n+1 edges
    np.testing.assert_allclose(edges, [0.0, 0.25, 0.5, 0.75, 1.0])
    # density=True turns counts into a pdf that integrates to 1
    dens, e = np.histogram(x, bins=4, range=(0.0, 1.0), density=True)
    np.testing.assert_allclose((dens * np.diff(e)).sum(), 1.0)


# AI Example 038: Weighted average (e.g. ensemble or sample weights)
def weighted_mean(values: NDArray[np.float64], weights: NDArray[np.float64]) -> float:
    """Weighted mean of model predictions in an ensemble."""
    return float(np.average(values, weights=weights))


def test_038_weighted_average() -> None:
    preds = np.array([0.2, 0.6, 0.9])
    w = np.array([1.0, 1.0, 2.0])
    assert weighted_mean(preds, w) == pytest.approx((0.2 + 0.6 + 1.8) / 4)
    # Equal weights collapse to the plain mean
    assert weighted_mean(preds, np.ones(3)) == pytest.approx(preds.mean())
    # Weights need not be normalised
    assert weighted_mean(preds, w * 10) == pytest.approx(weighted_mean(preds, w))
    # Zero total weight is an error, not a silent NaN
    with pytest.raises(ZeroDivisionError):
        np.average(preds, weights=np.zeros(3))


# AI Example 039: nan-aware reductions for missing data
def fill_nan_with_mean(x: NDArray[np.float64]) -> NDArray[np.float64]:
    """Mean imputation: replace NaN in each column by that column's nanmean."""
    col_means = np.nanmean(x, axis=0)
    return np.where(np.isnan(x), col_means, x)


def test_039_nan_aware_functions() -> None:
    x = np.array([[1.0, np.nan], [3.0, 4.0], [np.nan, 8.0]])
    assert np.isnan(x.mean())  # plain mean is poisoned by NaN
    assert np.nanmean(x) == pytest.approx((1 + 3 + 4 + 8) / 4)
    np.testing.assert_allclose(np.nanmean(x, axis=0), [2.0, 6.0])
    assert np.nansum(x) == 16.0
    assert np.nanmax(x) == 8.0
    filled = fill_nan_with_mean(x)
    assert not np.isnan(filled).any()
    np.testing.assert_allclose(filled, [[1.0, 6.0], [3.0, 4.0], [2.0, 8.0]])


# AI Example 040: Moving average with np.convolve
def moving_average(x: NDArray[np.float64], window: int) -> NDArray[np.float64]:
    """Simple moving average (used to smooth noisy training-loss curves)."""
    kernel = np.ones(window) / window
    return np.convolve(x, kernel, mode="valid")  # only fully-overlapping positions


def test_040_moving_average_convolve() -> None:
    x = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])
    ma = moving_average(x, 3)
    np.testing.assert_allclose(ma, [2.0, 3.0, 4.0, 5.0])
    assert ma.size == x.size - 3 + 1  # "valid" shrinks by window-1
    # Smoothing reduces variance of noisy data
    rng = np.random.default_rng(5)
    noisy = rng.normal(size=300)
    assert moving_average(noisy, 10).std() < noisy.std()
    # A window of 1 is the identity
    np.testing.assert_allclose(moving_average(x, 1), x)

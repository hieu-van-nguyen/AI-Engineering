"""Regression metrics from scratch with numpy.

Topic: MAE, MSE/RMSE, R^2, MAPE, median absolute error, residual analysis,
adjusted R^2, outlier sensitivity, explained variance and Huber loss.
AI Examples 261-270.

These are the numbers you read off a forecasting or price-prediction model
report; each one answers a slightly different question about the errors.
"""

import numpy as np
import pytest
from numpy.typing import NDArray

FloatArr = NDArray[np.float64]


# AI Example 261: Mean absolute error (average miss, in the target's own units)
def mae(y_true: FloatArr, y_pred: FloatArr) -> float:
    return float(np.mean(np.abs(y_true - y_pred)))


def test_261_mae() -> None:
    y = np.array([3.0, -0.5, 2.0, 7.0])
    p = np.array([2.5, 0.0, 2.0, 8.0])
    assert mae(y, p) == pytest.approx(0.5)
    assert mae(y, y) == 0.0
    # Symmetric: over- and under-prediction cost the same
    assert mae(y, p) == pytest.approx(mae(p, y))


# AI Example 262: MSE and RMSE (squared errors; RMSE returns to target units)
def mse(y_true: FloatArr, y_pred: FloatArr) -> float:
    return float(np.mean((y_true - y_pred) ** 2))


def rmse(y_true: FloatArr, y_pred: FloatArr) -> float:
    return float(np.sqrt(mse(y_true, y_pred)))


def test_262_mse_rmse() -> None:
    y = np.array([3.0, -0.5, 2.0, 7.0])
    p = np.array([2.5, 0.0, 2.0, 8.0])
    assert mse(y, p) == pytest.approx(0.375)
    assert rmse(y, p) == pytest.approx(np.sqrt(0.375))
    # RMSE >= MAE always (Jensen's inequality); equal only if all errors have equal size
    assert rmse(y, p) >= mae(y, p)
    equal_errors = np.array([1.0, 1.0, 1.0, 1.0])
    assert rmse(y, y + equal_errors) == pytest.approx(mae(y, y + equal_errors))


# AI Example 263: R^2 compares the model with always predicting the mean (can go negative)
def r2_score(y_true: FloatArr, y_pred: FloatArr) -> float:
    ss_res = np.sum((y_true - y_pred) ** 2)
    ss_tot = np.sum((y_true - y_true.mean()) ** 2)
    return float(1.0 - ss_res / ss_tot)


def test_263_r2_including_negative() -> None:
    y = np.array([3.0, -0.5, 2.0, 7.0])
    assert r2_score(y, y) == pytest.approx(1.0)
    # Predicting the mean scores exactly 0: the baseline
    assert r2_score(y, np.full_like(y, y.mean())) == pytest.approx(0.0)
    assert r2_score(y, np.array([2.5, 0.0, 2.0, 8.0])) == pytest.approx(0.9486081370449679)
    # A model worse than the mean baseline has negative R^2
    bad = np.array([7.0, 2.0, -0.5, 3.0])
    assert r2_score(y, bad) < 0.0


# AI Example 264: MAPE with a guard against zero targets (percentage error is undefined there)
def mape(y_true: FloatArr, y_pred: FloatArr) -> float:
    mask = y_true != 0
    if not mask.any():
        raise ValueError("MAPE is undefined when every target is zero")
    return float(np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100)


def test_264_mape_zero_guard() -> None:
    y = np.array([100.0, 200.0, 0.0, 50.0])
    p = np.array([110.0, 180.0, 5.0, 50.0])
    # The zero-target row is skipped: (10% + 10% + 0%) / 3
    assert mape(y, p) == pytest.approx(20 / 3)
    with pytest.raises(ValueError, match="undefined"):
        mape(np.zeros(3), np.ones(3))
    # MAPE is asymmetric: under-forecasting is capped at 100%, over-forecasting is unbounded
    assert mape(np.array([100.0]), np.array([0.0])) == pytest.approx(100.0)
    assert mape(np.array([100.0]), np.array([300.0])) == pytest.approx(200.0)


# AI Example 265: Median absolute error is a robust summary of typical error
def median_ae(y_true: FloatArr, y_pred: FloatArr) -> float:
    return float(np.median(np.abs(y_true - y_pred)))


def test_265_median_absolute_error() -> None:
    y = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    p = np.array([1.5, 2.5, 3.5, 4.5, 105.0])  # last prediction is wildly off
    assert median_ae(y, p) == pytest.approx(0.5)
    # The mean absolute error is dragged up by the single bad prediction
    assert mae(y, p) > 20
    assert median_ae(y, p) < mae(y, p)


# AI Example 266: Residual analysis for a least-squares fit
def fit_line(x: FloatArr, y: FloatArr) -> tuple[float, float]:
    design = np.column_stack([np.ones_like(x), x])
    (intercept, slope), *_ = np.linalg.lstsq(design, y, rcond=None)
    return float(intercept), float(slope)


def test_266_residual_analysis() -> None:
    rng = np.random.default_rng(0)
    x = np.linspace(0, 10, 50)
    y = 2.0 + 3.0 * x + rng.normal(0, 1.0, size=50)
    intercept, slope = fit_line(x, y)
    residuals = y - (intercept + slope * x)
    # Least squares with an intercept forces residuals to average zero
    # and to be uncorrelated with the feature; both are model-check basics.
    assert abs(residuals.mean()) < 1e-10
    assert abs(np.dot(residuals, x - x.mean())) < 1e-8
    assert slope == pytest.approx(3.0, abs=0.2)
    assert residuals.std() == pytest.approx(1.0, abs=0.3)
    # A wrong (biased) model leaves a systematic residual mean: a red flag in practice
    biased_residuals = y - (intercept + slope * x + 2.0)
    assert biased_residuals.mean() == pytest.approx(-2.0)


# AI Example 267: Adjusted R^2 penalises useless features
def adjusted_r2(r2: float, n_samples: int, n_features: int) -> float:
    return 1.0 - (1.0 - r2) * (n_samples - 1) / (n_samples - n_features - 1)


def test_267_adjusted_r2() -> None:
    rng = np.random.default_rng(3)
    n = 30
    x = rng.normal(size=n)
    y = 1.0 + 2.0 * x + rng.normal(0, 1.0, size=n)
    noise = rng.normal(size=(n, 8))  # features unrelated to y

    def fit_r2(features: FloatArr) -> float:
        design = np.column_stack([np.ones(n), features])
        coef, *_ = np.linalg.lstsq(design, y, rcond=None)
        return r2_score(y, design @ coef)

    r2_small = fit_r2(x[:, None])
    r2_big = fit_r2(np.column_stack([x, noise]))
    # Plain R^2 never decreases when you add columns, even junk columns
    assert r2_big >= r2_small
    # Adjusted R^2 charges for each extra feature, so the junk model looks worse
    assert adjusted_r2(r2_big, n, 9) < adjusted_r2(r2_small, n, 1)
    # Always no larger than plain R^2 when the fit is imperfect
    assert adjusted_r2(r2_small, n, 1) <= r2_small


# AI Example 268: Outlier sensitivity of MSE versus MAE
def test_268_outlier_sensitivity() -> None:
    y = np.arange(10, dtype=np.float64)
    clean = y + 0.5
    dirty = clean.copy()
    dirty[-1] += 20.0  # one corrupted prediction
    mae_ratio = mae(y, dirty) / mae(y, clean)
    mse_ratio = mse(y, dirty) / mse(y, clean)
    # One outlier multiplies MAE by 5x but MSE by 169x: squaring amplifies big errors
    assert mae_ratio == pytest.approx((9 * 0.5 + 20.5) / 10 / 0.5)
    assert mse_ratio == pytest.approx((9 * 0.25 + 20.5**2) / 10 / 0.25)
    assert mse_ratio > 10 * mae_ratio


# AI Example 269: Explained variance ignores constant bias, R^2 does not
def explained_variance(y_true: FloatArr, y_pred: FloatArr) -> float:
    return float(1.0 - np.var(y_true - y_pred) / np.var(y_true))


def test_269_explained_variance() -> None:
    y = np.array([3.0, -0.5, 2.0, 7.0])
    shifted = y + 5.0  # perfect shape but a constant offset
    assert explained_variance(y, shifted) == pytest.approx(1.0)
    assert r2_score(y, shifted) < 0.0
    # With zero-mean errors the two metrics agree
    p = np.array([2.5, 0.0, 2.0, 8.0])
    centred = p - (p - y).mean()  # shift predictions so errors average to zero
    assert explained_variance(y, centred) == pytest.approx(r2_score(y, centred))


# AI Example 270: Huber loss: quadratic for small errors, linear for large ones
def huber_loss(y_true: FloatArr, y_pred: FloatArr, delta: float = 1.0) -> float:
    err = np.abs(y_true - y_pred)
    quad = 0.5 * err**2
    lin = delta * (err - 0.5 * delta)
    return float(np.mean(np.where(err <= delta, quad, lin)))


def test_270_huber_loss() -> None:
    y = np.zeros(2)
    small = np.array([0.5, -0.5])
    large = np.array([10.0, -10.0])
    # Small errors: half the MSE
    assert huber_loss(y, small) == pytest.approx(0.5 * mse(y, small))
    # Large errors: linear growth, delta * (|e| - delta/2)
    assert huber_loss(y, large) == pytest.approx(9.5)
    assert huber_loss(y, large) < 0.5 * mse(y, large)
    # Continuous and smooth at |e| == delta (both branches give 0.5 * delta^2)
    at_delta = np.array([1.0])
    assert huber_loss(np.zeros(1), at_delta) == pytest.approx(0.5)
    # Between MAE and MSE in robustness: tolerates the outlier far better than MSE
    assert huber_loss(y, large, delta=1.0) < mse(y, large) / 10

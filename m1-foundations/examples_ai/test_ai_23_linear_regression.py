"""Linear regression from scratch: normal equation, lstsq, R^2, ridge, pinv, residuals.

AI Examples 221-230.

Run with: pytest m1-foundations/examples_ai/test_ai_23_linear_regression.py -q
"""

import numpy as np
import pytest
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


def add_bias_column(x: FloatArray) -> FloatArray:
    """Prepend a column of ones so the first weight acts as the intercept."""
    return np.hstack([np.ones((x.shape[0], 1)), x])


# AI Example 221: Closed-form normal equation with a bias column
def fit_normal_equation(x: FloatArray, y: FloatArray) -> FloatArray:
    """Solve (X^T X) w = X^T y. np.linalg.solve is preferred over forming an explicit inverse."""
    return np.linalg.solve(x.T @ x, x.T @ y)


def test_221_normal_equation_with_bias_column() -> None:
    x = np.array([[0.0], [1.0], [2.0], [3.0]])
    y = 1.0 + 2.0 * x[:, 0]
    design = add_bias_column(x)
    assert design.shape == (4, 2)
    np.testing.assert_array_equal(design[:, 0], np.ones(4))  # the bias column
    w = fit_normal_equation(design, y)
    np.testing.assert_allclose(w, [1.0, 2.0], atol=1e-12)  # [intercept, slope]


# AI Example 222: Fitting noiseless data recovers the weights exactly
def test_222_noiseless_data_recovers_weights() -> None:
    rng = np.random.default_rng(0)
    true_w = np.array([0.5, -2.0, 3.0, 1.5])  # intercept + 3 feature weights
    x = rng.normal(size=(50, 3))
    design = add_bias_column(x)
    y = design @ true_w  # no noise
    w = fit_normal_equation(design, y)
    np.testing.assert_allclose(w, true_w, atol=1e-10)


# AI Example 223: Noisy data gives weights close to the truth
def test_223_noisy_data_close_to_truth() -> None:
    rng = np.random.default_rng(1)
    true_w = np.array([2.0, -1.0, 0.5])
    x = rng.normal(size=(500, 2))
    design = add_bias_column(x)
    y = design @ true_w + rng.normal(scale=0.1, size=500)
    w = fit_normal_equation(design, y)
    # Standard error is roughly 0.1/sqrt(500) ~ 0.005, so 0.05 is a generous bound
    np.testing.assert_allclose(w, true_w, atol=0.05)
    assert not np.allclose(w, true_w, atol=1e-6)  # noise means it is not exact


# AI Example 224: np.linalg.lstsq gives the same answer
def test_224_lstsq_equivalence() -> None:
    rng = np.random.default_rng(2)
    design = add_bias_column(rng.normal(size=(40, 3)))
    y = rng.normal(size=40)
    w_normal = fit_normal_equation(design, y)
    # rcond=None selects the modern default cutoff and avoids a FutureWarning
    w_lstsq, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
    np.testing.assert_allclose(w_normal, w_lstsq)
    assert rank == 4
    # lstsq uses SVD, so it is numerically safer than forming X^T X
    np.testing.assert_allclose(np.linalg.pinv(design) @ y, w_lstsq)


# AI Example 225: A predict function
def predict(x: FloatArray, w: FloatArray) -> FloatArray:
    """Predict from raw features: apply the bias column then take the dot product."""
    return add_bias_column(x) @ w


def test_225_predict_function() -> None:
    w = np.array([1.0, 2.0, -1.0])  # y = 1 + 2*x0 - x1
    x_new = np.array([[0.0, 0.0], [1.0, 1.0], [3.0, 2.0]])
    preds = predict(x_new, w)
    assert preds.shape == (3,)
    np.testing.assert_allclose(preds, [1.0, 2.0, 5.0])
    # Works for a single sample too, as long as it is 2-D
    assert predict(np.array([[1.0, 0.0]]), w).shape == (1,)


# AI Example 226: R^2 coefficient of determination
def r_squared(y_true: FloatArray, y_pred: FloatArray) -> float:
    """1 - SS_res / SS_tot: fraction of variance explained relative to predicting the mean."""
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = float(np.sum((y_true - y_true.mean()) ** 2))
    return 1.0 - ss_res / ss_tot


def test_226_r_squared() -> None:
    y = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    assert r_squared(y, y) == pytest.approx(1.0)  # perfect fit
    assert r_squared(y, np.full(5, y.mean())) == pytest.approx(0.0)  # predicting the mean
    # Worse than the mean baseline gives a negative R^2 (possible on held-out data)
    assert r_squared(y, y[::-1]) < 0.0
    assert r_squared(y, y + 0.1) == pytest.approx(1.0 - 0.05 / 10.0)


# AI Example 227: Ridge regression closed form shrinks weights
def fit_ridge(x: FloatArray, y: FloatArray, alpha: float) -> FloatArray:
    """w = (X^T X + alpha I)^-1 X^T y (no intercept here, so every weight is penalised)."""
    n_features = x.shape[1]
    return np.linalg.solve(x.T @ x + alpha * np.eye(n_features), x.T @ y)


def test_227_ridge_shrinks_weights() -> None:
    rng = np.random.default_rng(3)
    x = rng.normal(size=(30, 5))
    y = x @ np.array([3.0, -2.0, 1.0, 0.0, 4.0]) + rng.normal(scale=0.5, size=30)
    # alpha = 0 is ordinary least squares
    np.testing.assert_allclose(fit_ridge(x, y, 0.0), np.linalg.lstsq(x, y, rcond=None)[0])
    norms = [float(np.linalg.norm(fit_ridge(x, y, a))) for a in (0.0, 1.0, 10.0, 100.0, 1e6)]
    assert norms == sorted(norms, reverse=True)  # stronger penalty -> smaller weights
    assert norms[-1] < 1e-2  # huge penalty drives weights toward zero


# AI Example 228: Collinear features handled via pinv
def fit_pinv(x: FloatArray, y: FloatArray) -> FloatArray:
    """Minimum-norm least squares; works even when X^T X is singular."""
    return np.linalg.pinv(x) @ y


def test_228_collinear_features_with_pinv() -> None:
    rng = np.random.default_rng(4)
    a = rng.normal(size=20)
    x = np.column_stack([a, a, rng.normal(size=20)])  # first two columns are identical
    y = 2.0 * x[:, 0] + 1.0 * x[:, 2]
    assert np.linalg.matrix_rank(x) == 2  # rank deficient: no unique solution
    w = fit_pinv(x, y)  # no LinAlgError and no warnings
    np.testing.assert_allclose(x @ w, y, atol=1e-10)  # predictions are still exact
    # pinv splits the weight 2.0 evenly across the duplicate columns (smallest norm)
    np.testing.assert_allclose(w, [1.0, 1.0, 1.0], atol=1e-10)


# AI Example 229: Learning a line from two points
def line_through(p1: tuple[float, float], p2: tuple[float, float]) -> tuple[float, float]:
    """Return (intercept, slope) by solving the 2x2 normal equations."""
    x = np.array([[p1[0]], [p2[0]]])
    y = np.array([p1[1], p2[1]])
    w = fit_normal_equation(add_bias_column(x), y)
    return float(w[0]), float(w[1])


def test_229_line_from_two_points() -> None:
    intercept, slope = line_through((1.0, 3.0), (3.0, 7.0))
    assert slope == pytest.approx(2.0)
    assert intercept == pytest.approx(1.0)
    # Two parameters and two points: the line passes through both exactly
    assert intercept + slope * 1.0 == pytest.approx(3.0)
    assert intercept + slope * 3.0 == pytest.approx(7.0)


# AI Example 230: Residual properties (sum to zero with an intercept)
def residuals(x: FloatArray, y: FloatArray, w: FloatArray) -> FloatArray:
    return y - x @ w


def test_230_residuals_sum_to_zero_with_intercept() -> None:
    rng = np.random.default_rng(5)
    x = rng.normal(size=(60, 2))
    y = 4.0 + x @ np.array([1.0, -3.0]) + rng.normal(scale=0.7, size=60)
    design = add_bias_column(x)
    res = residuals(design, y, fit_normal_equation(design, y))
    # Normal equations imply X^T r = 0: residuals are orthogonal to every column,
    # and the all-ones column makes them sum to zero.
    assert abs(res.sum()) < 1e-10
    np.testing.assert_allclose(design.T @ res, 0.0, atol=1e-9)
    # Without an intercept this guarantee is lost
    w_no_bias = fit_normal_equation(x, y)
    assert abs((y - x @ w_no_bias).sum()) > 1e-3

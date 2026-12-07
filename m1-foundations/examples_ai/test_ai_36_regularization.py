"""Regularization for ML: L1/L2 penalties, weight decay, dropout, early stopping, batch norm, ridge vs lasso.

AI Examples 351-360.

Run with: pytest m1-foundations/examples_ai/test_ai_36_regularization.py -q
"""

import numpy as np
import pytest
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
BoolArray = NDArray[np.bool_]


# AI Example 351: L1 and L2 penalties and their gradients
def l1_penalty(w: FloatArray, lam: float) -> float:
    """lam * sum(|w|): encourages exact zeros (sparse models)."""
    return float(lam * np.sum(np.abs(w)))


def l2_penalty(w: FloatArray, lam: float) -> float:
    """0.5 * lam * sum(w^2): shrinks all weights smoothly toward zero."""
    return float(0.5 * lam * np.sum(w**2))


def l1_grad(w: FloatArray, lam: float) -> FloatArray:
    """Sub-gradient of the L1 penalty (np.sign gives 0 at w == 0)."""
    return lam * np.sign(w)


def l2_grad(w: FloatArray, lam: float) -> FloatArray:
    """Gradient of the L2 penalty: proportional to the weight itself."""
    return lam * w


def test_351_l1_l2_penalties_and_gradients() -> None:
    w = np.array([3.0, -4.0, 0.0])
    assert l1_penalty(w, 0.1) == pytest.approx(0.7)
    assert l2_penalty(w, 0.1) == pytest.approx(1.25)  # 0.5 * 0.1 * 25
    # L1 pushes every non-zero weight with the SAME force (sign only); L2 force scales with |w|
    np.testing.assert_allclose(l1_grad(w, 0.1), [0.1, -0.1, 0.0])
    np.testing.assert_allclose(l2_grad(w, 0.1), [0.3, -0.4, 0.0])
    # Check the L2 gradient against a central finite difference
    eps = 1e-6
    numeric = np.array(
        [
            (l2_penalty(w + eps * e, 0.1) - l2_penalty(w - eps * e, 0.1)) / (2 * eps)
            for e in np.eye(3)
        ]
    )
    np.testing.assert_allclose(numeric, l2_grad(w, 0.1), atol=1e-6)


# AI Example 352: Weight decay shrinks the weight norm
def sgd_with_weight_decay(w0: FloatArray, lr: float, wd: float, steps: int) -> FloatArray:
    """Gradient descent where the data-loss gradient is zero: only decay acts on w."""
    w = w0.copy()
    for _ in range(steps):
        w = w - lr * wd * w  # equivalent to w *= (1 - lr * wd)
    return w


def test_352_weight_decay_shrinks_weight_norm() -> None:
    w0 = np.array([1.0, -2.0, 2.0])  # norm 3
    no_decay = sgd_with_weight_decay(w0, lr=0.1, wd=0.0, steps=50)
    decayed = sgd_with_weight_decay(w0, lr=0.1, wd=0.5, steps=50)
    assert np.linalg.norm(no_decay) == pytest.approx(3.0)
    assert np.linalg.norm(decayed) < np.linalg.norm(w0)
    # Closed form: each step multiplies the weights by (1 - lr*wd)
    np.testing.assert_allclose(decayed, w0 * (1 - 0.1 * 0.5) ** 50)


# AI Example 353: Inverted dropout mask preserves the expectation
def dropout_forward(x: FloatArray, p: float, rng: np.random.Generator) -> tuple[FloatArray, BoolArray]:
    """Zero each unit with probability p and scale survivors by 1/(1-p) ("inverted" dropout)."""
    keep = rng.random(x.shape) >= p
    return x * keep / (1.0 - p), keep


def test_353_dropout_mask_inverted_scaling_preserves_expectation() -> None:
    rng = np.random.default_rng(0)
    x = np.ones(100_000)
    out, keep = dropout_forward(x, p=0.3, rng=rng)
    # Roughly 30% of units are dropped
    assert abs((~keep).mean() - 0.3) < 0.01
    # Survivors are scaled up, dropped units are exactly zero
    np.testing.assert_allclose(out[keep], 1 / 0.7)
    assert np.all(out[~keep] == 0.0)
    # E[output] == input, so no rescaling is needed at inference time
    assert out.mean() == pytest.approx(1.0, rel=0.02)
    # Same seed -> same mask
    _, keep2 = dropout_forward(x, p=0.3, rng=np.random.default_rng(0))
    np.testing.assert_array_equal(keep, keep2)


# AI Example 354: Dropout is switched off at eval time
def dropout_layer(
    x: FloatArray, p: float, training: bool, rng: np.random.Generator
) -> FloatArray:
    """Apply dropout only in training mode (like model.train() vs model.eval())."""
    if not training:
        return x
    return dropout_forward(x, p, rng)[0]


def test_354_dropout_off_at_eval() -> None:
    x = np.arange(1.0, 9.0)
    rng = np.random.default_rng(1)
    evaluated = dropout_layer(x, p=0.5, training=False, rng=rng)
    np.testing.assert_array_equal(evaluated, x)  # identity, deterministic
    trained = dropout_layer(x, p=0.5, training=True, rng=rng)
    assert not np.array_equal(trained, x)  # something was dropped or rescaled


# AI Example 355: Early stopping with patience on a scripted loss list
def early_stopping(val_losses: list[float], patience: int) -> tuple[int, int]:
    """Return (best_epoch, stop_epoch): stop after `patience` epochs without improvement."""
    best = float("inf")
    best_epoch = 0
    bad_epochs = 0
    for epoch, loss in enumerate(val_losses):
        if loss < best:
            best, best_epoch, bad_epochs = loss, epoch, 0
        else:
            bad_epochs += 1
            if bad_epochs >= patience:
                return best_epoch, epoch
    return best_epoch, len(val_losses) - 1


def test_355_early_stopping_with_patience() -> None:
    losses = [1.0, 0.8, 0.6, 0.55, 0.56, 0.57, 0.58, 0.40]
    best_epoch, stop_epoch = early_stopping(losses, patience=3)
    assert best_epoch == 3  # lowest loss before validation started to rise
    assert stop_epoch == 6  # three bad epochs (4, 5, 6) -> stop; the later 0.40 is never seen
    # With more patience the late improvement is found
    assert early_stopping(losses, patience=5) == (7, 7)


# AI Example 356: Overfitting shows up as low train error but high validation error
def poly_fit(x: FloatArray, y: FloatArray, degree: int) -> FloatArray:
    """Least-squares polynomial coefficients via lstsq (avoids np.polyfit RankWarning)."""
    coeffs, *_ = np.linalg.lstsq(np.vander(x, degree + 1), y, rcond=None)
    return coeffs


def poly_mse(coeffs: FloatArray, x: FloatArray, y: FloatArray) -> float:
    pred = np.vander(x, len(coeffs)) @ coeffs
    return float(np.mean((pred - y) ** 2))


def test_356_overfitting_train_vs_validation_error() -> None:
    rng = np.random.default_rng(0)
    x_train = np.linspace(-1, 1, 10)
    x_val = np.linspace(-0.95, 0.95, 40)
    y_train = np.sin(np.pi * x_train) + rng.normal(0, 0.3, x_train.shape)
    y_val = np.sin(np.pi * x_val) + rng.normal(0, 0.3, x_val.shape)

    simple = poly_fit(x_train, y_train, degree=3)
    complex_ = poly_fit(x_train, y_train, degree=9)  # 10 params for 10 points: interpolates noise
    # The flexible model fits training data (almost) perfectly...
    assert poly_mse(complex_, x_train, y_train) < poly_mse(simple, x_train, y_train)
    assert poly_mse(complex_, x_train, y_train) < 1e-12
    # ...but generalises worse: the generalisation gap is the signature of overfitting
    assert poly_mse(complex_, x_val, y_val) > poly_mse(simple, x_val, y_val)


# AI Example 357: Data augmentation by noise and flip
def add_noise(x: FloatArray, sigma: float, rng: np.random.Generator) -> FloatArray:
    """Return a noisy copy (never mutate the original training data)."""
    return x + rng.normal(0.0, sigma, x.shape)


def horizontal_flip(img: FloatArray) -> FloatArray:
    """Flip an (H, W) image left-right."""
    return img[:, ::-1]


def test_357_data_augmentation_noise_and_flip() -> None:
    img = np.arange(12.0).reshape(3, 4)
    original = img.copy()
    flipped = horizontal_flip(img)
    np.testing.assert_array_equal(flipped[:, 0], img[:, -1])
    np.testing.assert_array_equal(horizontal_flip(flipped), img)  # flip is an involution

    noisy = add_noise(img, 0.1, np.random.default_rng(3))
    assert noisy.shape == img.shape
    assert not np.array_equal(noisy, img)
    np.testing.assert_allclose(noisy, img, atol=0.6)  # small perturbation (6 sigma)
    np.testing.assert_array_equal(img, original)  # source untouched
    # Seeded -> reproducible augmentation
    np.testing.assert_array_equal(noisy, add_noise(img, 0.1, np.random.default_rng(3)))


# AI Example 358: Batch normalisation forward statistics
def batch_norm_forward(
    x: FloatArray, gamma: FloatArray, beta: FloatArray, eps: float = 1e-5
) -> FloatArray:
    """Normalise each feature over the batch axis (axis 0), then scale and shift."""
    mean = x.mean(axis=0)
    var = x.var(axis=0)
    return gamma * (x - mean) / np.sqrt(var + eps) + beta


def test_358_batch_norm_forward_statistics() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(loc=5.0, scale=3.0, size=(256, 4))
    ones, zeros = np.ones(4), np.zeros(4)
    out = batch_norm_forward(x, ones, zeros)
    np.testing.assert_allclose(out.mean(axis=0), 0.0, atol=1e-8)
    np.testing.assert_allclose(out.var(axis=0), 1.0, atol=1e-4)
    # gamma/beta let the network undo the normalisation if that helps
    out2 = batch_norm_forward(x, gamma=np.full(4, 2.0), beta=np.full(4, 7.0))
    np.testing.assert_allclose(out2.mean(axis=0), 7.0, atol=1e-8)
    np.testing.assert_allclose(out2.std(axis=0), 2.0, atol=1e-3)


# AI Example 359: Validation curve selects the best hyperparameter
def ridge_fit(X: FloatArray, y: FloatArray, lam: float) -> FloatArray:
    """Closed-form ridge regression: (X^T X + lam I)^-1 X^T y."""
    d = X.shape[1]
    return np.linalg.solve(X.T @ X + lam * np.eye(d), X.T @ y)


def validation_curve(
    X_tr: FloatArray, y_tr: FloatArray, X_va: FloatArray, y_va: FloatArray, lams: list[float]
) -> list[float]:
    """Validation MSE for each candidate regularisation strength."""
    return [float(np.mean((X_va @ ridge_fit(X_tr, y_tr, lam) - y_va) ** 2)) for lam in lams]


def test_359_validation_curve_selects_best_hyperparameter() -> None:
    rng = np.random.default_rng(0)
    x_tr = np.linspace(-1, 1, 12)
    x_va = np.linspace(-0.95, 0.95, 60)
    y_tr = np.sin(np.pi * x_tr) + rng.normal(0, 0.3, x_tr.shape)
    y_va = np.sin(np.pi * x_va)
    X_tr = np.vander(x_tr, 10)
    X_va = np.vander(x_va, 10)

    lams = [1e-10, 1e-6, 1e-3, 1e-1, 1.0, 100.0, 1e4]
    errors = validation_curve(X_tr, y_tr, X_va, y_va, lams)
    best = int(np.argmin(errors))
    # U-shaped curve: too little regularisation overfits, too much underfits
    assert 0 < best < len(lams) - 1
    assert errors[best] < errors[0]
    assert errors[best] < errors[-1]


# AI Example 360: Ridge vs lasso sparsity via soft-thresholding
def soft_threshold(z: FloatArray, t: float) -> FloatArray:
    """Lasso proximal operator: shrink towards zero and clip to exactly zero inside [-t, t]."""
    return np.sign(z) * np.maximum(np.abs(z) - t, 0.0)


def test_360_ridge_vs_lasso_coefficient_sparsity() -> None:
    rng = np.random.default_rng(0)
    # Orthonormal design -> closed forms: ridge = ols / (1 + lam), lasso = soft(ols, lam)
    Q, _ = np.linalg.qr(rng.normal(size=(50, 5)))
    true_w = np.array([3.0, -2.0, 0.05, 0.0, 0.1])
    y = Q @ true_w + rng.normal(0, 0.01, 50)
    ols = Q.T @ y
    lam = 0.5

    ridge = ols / (1 + lam)
    lasso = soft_threshold(ols, lam)
    # The closed-form ridge agrees with the general solver
    np.testing.assert_allclose(ridge, ridge_fit(Q, y, lam), atol=1e-10)
    # Ridge shrinks but never reaches zero; lasso zeroes the small coefficients exactly
    assert np.count_nonzero(ridge) == 5
    np.testing.assert_array_equal(lasso[2:], 0.0)
    assert np.count_nonzero(lasso) == 2
    # Large coefficients keep their sign, reduced by exactly lam
    np.testing.assert_allclose(lasso[:2], np.sign(ols[:2]) * (np.abs(ols[:2]) - lam))

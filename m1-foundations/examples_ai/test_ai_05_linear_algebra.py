"""NumPy linear algebra for AI/ML: matmul, norms, solve, eigen, SVD, rank, least squares.

AI Examples 041-050.

Run with: pytest m1-foundations/examples_ai/test_ai_05_linear_algebra.py -q
"""

import numpy as np
import pytest
from numpy.typing import NDArray


# AI Example 041: dot, matmul and @ in a dense layer
def dense_forward(
    x: NDArray[np.float64], w: NDArray[np.float64], b: NDArray[np.float64]
) -> NDArray[np.float64]:
    """Fully connected layer: (n, d_in) @ (d_in, d_out) + (d_out,)."""
    return x @ w + b


def test_041_dot_matmul_operator() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(size=(4, 3))
    w = rng.normal(size=(3, 2))
    b = np.array([0.5, -0.5])
    out = dense_forward(x, w, b)
    assert out.shape == (4, 2)
    np.testing.assert_allclose(x @ w, np.matmul(x, w))
    np.testing.assert_allclose(x @ w, np.dot(x, w))  # for 2-D, dot == matmul
    # Vector dot product gives a scalar
    assert np.dot(np.array([1.0, 2.0, 3.0]), np.array([4.0, 5.0, 6.0])) == 32.0
    # `*` is element-wise, `@` is matrix multiplication
    a = np.array([[1.0, 2.0], [3.0, 4.0]])
    np.testing.assert_array_equal(a * a, [[1, 4], [9, 16]])
    np.testing.assert_array_equal(a @ a, [[7, 10], [15, 22]])


# AI Example 042: Transpose and (AB)^T = B^T A^T
def gram_matrix(x: NDArray[np.float64]) -> NDArray[np.float64]:
    """X^T X: the (d, d) Gram matrix of features."""
    return x.T @ x


def test_042_transpose() -> None:
    a = np.arange(6, dtype=np.float64).reshape(2, 3)
    assert a.T.shape == (3, 2)
    assert np.shares_memory(a, a.T)  # transpose is a view
    np.testing.assert_array_equal(a.T.T, a)
    b = np.arange(12, dtype=np.float64).reshape(3, 4)
    np.testing.assert_allclose((a @ b).T, b.T @ a.T)
    g = gram_matrix(a)
    assert g.shape == (3, 3)
    np.testing.assert_allclose(g, g.T)  # Gram matrices are symmetric


# AI Example 043: Vector and matrix norms (L1, L2, Frobenius)
def l2_regularization(w: NDArray[np.float64], lam: float) -> float:
    """Ridge penalty lam * ||w||_2^2."""
    return lam * float(np.linalg.norm(w) ** 2)


def test_043_norms() -> None:
    v = np.array([3.0, -4.0])
    assert np.linalg.norm(v) == pytest.approx(5.0)  # L2
    assert np.linalg.norm(v, ord=1) == pytest.approx(7.0)  # L1 (lasso penalty)
    assert np.linalg.norm(v, ord=np.inf) == pytest.approx(4.0)  # max abs
    m = np.array([[1.0, 2.0], [3.0, 4.0]])
    assert np.linalg.norm(m) == pytest.approx(np.sqrt(30.0))  # Frobenius by default
    assert l2_regularization(v, 0.1) == pytest.approx(2.5)
    # Triangle inequality
    u = np.array([1.0, 1.0])
    assert np.linalg.norm(u + v) <= np.linalg.norm(u) + np.linalg.norm(v)


# AI Example 044: Inverse vs solve for linear systems
def solve_system(a: NDArray[np.float64], b: NDArray[np.float64]) -> NDArray[np.float64]:
    """Solve A x = b. Prefer solve() over inv(A) @ b: faster and more accurate."""
    return np.linalg.solve(a, b)


def test_044_inverse_and_solve() -> None:
    a = np.array([[2.0, 1.0], [1.0, 3.0]])
    b = np.array([3.0, 5.0])
    x = solve_system(a, b)
    np.testing.assert_allclose(a @ x, b)
    np.testing.assert_allclose(x, [0.8, 1.4])
    np.testing.assert_allclose(np.linalg.inv(a) @ b, x)
    np.testing.assert_allclose(a @ np.linalg.inv(a), np.eye(2), atol=1e-12)
    # A singular matrix has no inverse
    with pytest.raises(np.linalg.LinAlgError):
        np.linalg.inv(np.array([[1.0, 2.0], [2.0, 4.0]]))


# AI Example 045: Determinant and invertibility
def is_invertible(a: NDArray[np.float64], tol: float = 1e-12) -> bool:
    """Square matrix is invertible when its determinant is non-zero."""
    return abs(float(np.linalg.det(a))) > tol


def test_045_determinant() -> None:
    assert np.linalg.det(np.eye(3)) == pytest.approx(1.0)
    a = np.array([[1.0, 2.0], [3.0, 4.0]])
    assert np.linalg.det(a) == pytest.approx(-2.0)
    assert is_invertible(a)
    assert not is_invertible(np.array([[1.0, 2.0], [2.0, 4.0]]))  # dependent rows
    # det(AB) = det(A) det(B)
    b = np.array([[0.0, 1.0], [1.0, 0.0]])
    assert np.linalg.det(a @ b) == pytest.approx(np.linalg.det(a) * np.linalg.det(b))
    # Scaling a 2x2 matrix by c scales the determinant by c^2
    assert np.linalg.det(3.0 * a) == pytest.approx(9.0 * np.linalg.det(a))


# AI Example 046: Eigenvalues of a symmetric matrix (PCA on a covariance matrix)
def principal_axes(cov: NDArray[np.float64]) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Eigenvalues (descending) and matching eigenvectors (columns) of a symmetric matrix."""
    vals, vecs = np.linalg.eigh(cov)  # eigh: for symmetric/Hermitian, ascending order
    order = np.argsort(vals)[::-1]
    return vals[order], vecs[:, order]


def test_046_symmetric_eigenvalues() -> None:
    cov = np.array([[2.0, 1.0], [1.0, 2.0]])
    vals, vecs = principal_axes(cov)
    np.testing.assert_allclose(vals, [3.0, 1.0])
    for i in range(2):  # definition: A v = lambda v
        np.testing.assert_allclose(cov @ vecs[:, i], vals[i] * vecs[:, i], atol=1e-12)
    np.testing.assert_allclose(vecs.T @ vecs, np.eye(2), atol=1e-12)  # orthonormal
    # trace = sum of eigenvalues, det = product of eigenvalues
    assert np.trace(cov) == pytest.approx(vals.sum())
    assert np.linalg.det(cov) == pytest.approx(vals.prod())


# AI Example 047: SVD reconstruction and low-rank approximation
def low_rank_approx(a: NDArray[np.float64], k: int) -> NDArray[np.float64]:
    """Best rank-k approximation of `a` by keeping the top-k singular values."""
    u, s, vt = np.linalg.svd(a, full_matrices=False)
    return (u[:, :k] * s[:k]) @ vt[:k]


def test_047_svd_reconstruction() -> None:
    rng = np.random.default_rng(1)
    a = rng.normal(size=(5, 3))
    u, s, vt = np.linalg.svd(a, full_matrices=False)
    assert u.shape == (5, 3) and s.shape == (3,) and vt.shape == (3, 3)
    np.testing.assert_allclose((u * s) @ vt, a, atol=1e-12)  # exact reconstruction
    assert np.all(np.diff(s) <= 0)  # singular values come sorted descending
    # Truncation error (Frobenius) equals the discarded singular values (Eckart-Young)
    approx = low_rank_approx(a, 2)
    err = np.linalg.norm(a - approx)
    assert err == pytest.approx(s[2])
    assert np.linalg.matrix_rank(approx) == 2


# AI Example 048: Matrix rank and redundant features
def has_redundant_features(x: NDArray[np.float64]) -> bool:
    """True when some feature column is a linear combination of the others."""
    return int(np.linalg.matrix_rank(x)) < x.shape[1]


def test_048_matrix_rank() -> None:
    rng = np.random.default_rng(2)
    base = rng.normal(size=(6, 2))
    independent = base
    redundant = np.column_stack([base, base[:, 0] + 2.0 * base[:, 1]])  # 3rd = combo of first two
    assert np.linalg.matrix_rank(independent) == 2
    assert np.linalg.matrix_rank(redundant) == 2  # 3 columns but only rank 2
    assert not has_redundant_features(independent)
    assert has_redundant_features(redundant)
    assert np.linalg.matrix_rank(np.eye(4)) == 4
    assert np.linalg.matrix_rank(np.zeros((3, 3))) == 0


# AI Example 049: Least squares with lstsq (linear regression)
def fit_linear(x: NDArray[np.float64], y: NDArray[np.float64]) -> NDArray[np.float64]:
    """Fit y ~ w0 + w1*x by least squares; returns [w0, w1]."""
    design = np.column_stack([np.ones_like(x), x])  # bias column + feature
    coeffs, *_ = np.linalg.lstsq(design, y, rcond=None)
    return coeffs


def test_049_lstsq_regression() -> None:
    rng = np.random.default_rng(3)
    x = np.linspace(-1.0, 1.0, 30)
    y = 2.0 + 3.0 * x
    np.testing.assert_allclose(fit_linear(x, y), [2.0, 3.0], atol=1e-10)  # noiseless: exact
    noisy = y + rng.normal(scale=0.05, size=x.size)
    w = fit_linear(x, noisy)
    np.testing.assert_allclose(w, [2.0, 3.0], atol=0.1)
    # lstsq solves the normal equations (X^T X) w = X^T y
    design = np.column_stack([np.ones_like(x), x])
    w_normal = np.linalg.solve(design.T @ design, design.T @ noisy)
    np.testing.assert_allclose(w, w_normal, atol=1e-10)
    # Residuals are orthogonal to the columns of the design matrix
    residual = noisy - design @ w
    np.testing.assert_allclose(design.T @ residual, 0.0, atol=1e-10)


# AI Example 050: Trace and diagonal
def diag_and_trace(a: NDArray[np.float64]) -> tuple[NDArray[np.float64], float]:
    """Return the diagonal of a square matrix and its trace."""
    return np.diagonal(a), float(np.trace(a))


def test_050_trace_and_diagonal() -> None:
    a = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]])
    d, t = diag_and_trace(a)
    np.testing.assert_array_equal(d, [1, 5, 9])
    assert t == 15.0 == d.sum()
    # np.diag builds a matrix from a vector, and extracts from a matrix
    np.testing.assert_array_equal(np.diag(np.array([1.0, 2.0])), [[1, 0], [0, 2]])
    np.testing.assert_array_equal(np.diag(a), d)
    # trace(AB) = trace(BA), even though AB != BA in general
    b = np.arange(9, dtype=np.float64).reshape(3, 3)
    assert np.trace(a @ b) == pytest.approx(np.trace(b @ a))
    assert not np.allclose(a @ b, b @ a)
    # Off-diagonals: k=1 is the first super-diagonal
    np.testing.assert_array_equal(np.diagonal(a, offset=1), [2, 6])

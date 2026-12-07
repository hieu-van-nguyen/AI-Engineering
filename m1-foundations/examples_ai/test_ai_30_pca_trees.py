"""PCA and decision trees from scratch with numpy.

Topic: PCA via covariance eigendecomposition and via SVD, explained variance,
reconstruction error, whitening, then decision stumps, Gini/entropy impurity,
a small recursive decision tree and impurity-based feature importance.
AI Examples 291-300.

PCA is the standard tool for compressing features and removing correlation;
trees are the building block of random forests and gradient boosting.
"""

from dataclasses import dataclass

import numpy as np
import pytest
from numpy.typing import NDArray

FloatArr = NDArray[np.float64]
IntArr = NDArray[np.int_]


def correlated_data(n: int = 200, seed: int = 0) -> FloatArr:
    """3-D data with one dominant direction, one weaker one and one tiny one."""
    rng = np.random.default_rng(seed)
    latent = rng.normal(size=(n, 3)) * np.array([5.0, 2.0, 0.3])
    mix = np.array([[0.8, 0.6, 0.0], [-0.6, 0.8, 0.0], [0.0, 0.0, 1.0]])
    return latent @ mix + np.array([10.0, -3.0, 1.0])


@dataclass
class PCAResult:
    mean: FloatArr
    components: FloatArr  # shape (n_components, n_features), rows are unit vectors
    eigenvalues: FloatArr  # variance along each component, descending


# AI Example 291: PCA via eigendecomposition of the covariance matrix
def pca_eig(x: FloatArr) -> PCAResult:
    mean = x.mean(axis=0)
    xc = x - mean  # PCA needs centred data
    cov = xc.T @ xc / (len(x) - 1)
    vals, vecs = np.linalg.eigh(cov)  # eigh: symmetric matrices, ascending order
    order = np.argsort(vals)[::-1]
    return PCAResult(mean, vecs[:, order].T, vals[order])


def test_291_pca_covariance_eig() -> None:
    x = correlated_data()
    res = pca_eig(x)
    # Components are orthonormal
    np.testing.assert_allclose(res.components @ res.components.T, np.eye(3), atol=1e-10)
    assert np.all(np.diff(res.eigenvalues) <= 0)  # sorted descending
    scores = (x - res.mean) @ res.components.T
    # The variance of each score column equals its eigenvalue, and the scores are uncorrelated
    np.testing.assert_allclose(scores.var(axis=0, ddof=1), res.eigenvalues)
    cov_scores = np.cov(scores, rowvar=False)
    np.testing.assert_allclose(cov_scores - np.diag(np.diag(cov_scores)), 0.0, atol=1e-8)
    # Latent std devs were 5, 2, 0.3 so eigenvalues should be near 25, 4, 0.09
    np.testing.assert_allclose(res.eigenvalues, [25, 4, 0.09], rtol=0.3)


# AI Example 292: PCA via SVD gives the same components and eigenvalues
def pca_svd(x: FloatArr) -> PCAResult:
    mean = x.mean(axis=0)
    _, s, vt = np.linalg.svd(x - mean, full_matrices=False)
    return PCAResult(mean, vt, s**2 / (len(x) - 1))  # singular values -> variances


def test_292_pca_svd_equivalence() -> None:
    x = correlated_data()
    a, b = pca_eig(x), pca_svd(x)
    np.testing.assert_allclose(a.eigenvalues, b.eigenvalues, rtol=1e-8)
    # Eigenvectors are only defined up to sign, so compare |cosine similarity| = 1
    cos = np.abs(np.sum(a.components * b.components, axis=1))
    np.testing.assert_allclose(cos, 1.0, atol=1e-8)
    # SVD is the numerically preferred route: it never forms the covariance matrix
    np.testing.assert_allclose(a.mean, b.mean)


# AI Example 293: Explained variance ratio sums to 1
def explained_variance_ratio(eigenvalues: FloatArr) -> FloatArr:
    return eigenvalues / eigenvalues.sum()


def test_293_explained_variance_ratio() -> None:
    x = correlated_data()
    ratio = explained_variance_ratio(pca_svd(x).eigenvalues)
    assert ratio.sum() == pytest.approx(1.0)
    assert np.all(ratio > 0) and np.all(np.diff(ratio) <= 0)
    # Total variance is preserved by the rotation: sum of eigenvalues == trace of covariance
    assert pca_svd(x).eigenvalues.sum() == pytest.approx(np.trace(np.cov(x, rowvar=False)))
    # Two components capture almost everything: a typical "keep 95% variance" rule picks k=2
    cumulative = np.cumsum(ratio)
    assert int(np.searchsorted(cumulative, 0.95) + 1) == 2


# AI Example 294: Projection and reconstruction error shrinks as components are added
def reconstruct(x: FloatArr, res: PCAResult, k: int) -> FloatArr:
    comps = res.components[:k]
    return (x - res.mean) @ comps.T @ comps + res.mean  # project down, then map back up


def test_294_reconstruction_error() -> None:
    x = correlated_data()
    res = pca_svd(x)
    errors = [float(np.sum((x - reconstruct(x, res, k)) ** 2)) for k in (0, 1, 2, 3)]
    assert errors[0] > errors[1] > errors[2] > errors[3]
    assert errors[3] == pytest.approx(0.0, abs=1e-9)  # full rank: lossless
    # Error from keeping k components = (n-1) * sum of the discarded eigenvalues
    n = len(x)
    assert errors[1] == pytest.approx((n - 1) * res.eigenvalues[1:].sum())
    assert errors[2] == pytest.approx((n - 1) * res.eigenvalues[2:].sum())
    # Compressed representation: 3 numbers per row become 2 (what embeddings compression does)
    scores = (x - res.mean) @ res.components[:2].T
    assert scores.shape == (n, 2)


# AI Example 295: Whitening gives identity covariance (decorrelate + unit variance)
def whiten(x: FloatArr, eps: float = 1e-12) -> FloatArr:
    res = pca_svd(x)
    scores = (x - res.mean) @ res.components.T
    return scores / np.sqrt(res.eigenvalues + eps)


def test_295_whitening() -> None:
    x = correlated_data()
    # Raw features are correlated with very different variances
    raw_cov = np.cov(x, rowvar=False)
    assert abs(raw_cov[0, 1]) > 1.0
    z = whiten(x)
    np.testing.assert_allclose(np.cov(z, rowvar=False), np.eye(3), atol=1e-6)
    np.testing.assert_allclose(z.mean(axis=0), 0.0, atol=1e-10)
    assert z.shape == x.shape


# AI Example 296: Decision stump: best single split chosen by weighted Gini
def gini(y: IntArr) -> float:
    if len(y) == 0:
        return 0.0
    p = np.bincount(y) / len(y)
    return float(1.0 - np.sum(p**2))


def best_split(x: FloatArr, y: IntArr) -> tuple[int, float, float] | None:
    """Return (feature, threshold, weighted child gini) of the best split, or None."""
    best: tuple[int, float, float] | None = None
    n = len(y)
    for f in range(x.shape[1]):
        values = np.unique(x[:, f])
        for t in (values[:-1] + values[1:]) / 2:  # midpoints between distinct values
            left = x[:, f] <= t
            score = (left.sum() * gini(y[left]) + (~left).sum() * gini(y[~left])) / n
            if best is None or score < best[2] - 1e-12:  # strict: first best split wins
                best = (f, float(t), score)
    return best


def test_296_decision_stump() -> None:
    # Feature 0 separates the classes perfectly at 5; feature 1 is useless
    x = np.array([[1.0, 7.0], [2.0, 1.0], [3.0, 9.0], [7.0, 2.0], [8.0, 8.0], [9.0, 3.0]])
    y = np.array([0, 0, 0, 1, 1, 1])
    split = best_split(x, y)
    assert split is not None
    feature, threshold, score = split
    assert feature == 0
    assert threshold == pytest.approx(5.0)
    assert score == pytest.approx(0.0)  # both children are pure
    # No split is possible if all feature values are identical
    assert best_split(np.ones((4, 2)), np.array([0, 1, 0, 1])) is None


# AI Example 297: Gini and entropy impurity functions
def entropy(y: IntArr) -> float:
    p = np.bincount(y) / len(y)
    p = p[p > 0]  # define 0 * log(0) = 0 to avoid log(0)
    return float(-np.sum(p * np.log2(p)))


def test_297_gini_and_entropy() -> None:
    pure = np.array([1, 1, 1, 1])
    even = np.array([0, 1, 0, 1])
    skew = np.array([0, 0, 0, 1])
    assert gini(pure) == 0.0 and entropy(pure) == 0.0
    assert gini(even) == pytest.approx(0.5) and entropy(even) == pytest.approx(1.0)
    assert gini(skew) == pytest.approx(1 - (0.75**2 + 0.25**2))
    assert entropy(skew) == pytest.approx(-(0.75 * np.log2(0.75) + 0.25 * np.log2(0.25)))
    # Both measures rank the three nodes the same way: pure < skewed < even
    assert gini(pure) < gini(skew) < gini(even)
    assert entropy(pure) < entropy(skew) < entropy(even)
    # Uniform 4-class node: gini = 1 - 1/4, entropy = 2 bits
    uniform = np.array([0, 1, 2, 3])
    assert gini(uniform) == pytest.approx(0.75) and entropy(uniform) == pytest.approx(2.0)


# AI Example 298: A small recursive decision tree with max_depth
@dataclass
class Node:
    n: int
    value: IntArr  # class counts at this node
    feature: int | None = None
    threshold: float = 0.0
    decrease: float = 0.0  # n * (parent impurity - weighted child impurity)
    left: "Node | None" = None
    right: "Node | None" = None

    @property
    def is_leaf(self) -> bool:
        return self.left is None


def build_tree(x: FloatArr, y: IntArr, max_depth: int, n_classes: int, depth: int = 0) -> Node:
    node = Node(n=len(y), value=np.bincount(y, minlength=n_classes))
    if depth >= max_depth or gini(y) == 0.0:  # stop: depth cap reached or node already pure
        return node
    split = best_split(x, y)
    if split is None:
        return node
    f, t, child_gini = split
    mask = x[:, f] <= t
    node.feature, node.threshold = f, t
    node.decrease = len(y) * (gini(y) - child_gini)
    node.left = build_tree(x[mask], y[mask], max_depth, n_classes, depth + 1)
    node.right = build_tree(x[~mask], y[~mask], max_depth, n_classes, depth + 1)
    return node


def tree_depth(node: Node) -> int:
    if node.is_leaf:
        return 0
    assert node.left is not None and node.right is not None
    return 1 + max(tree_depth(node.left), tree_depth(node.right))


def predict_one(node: Node, row: FloatArr) -> int:
    while not node.is_leaf:
        assert node.feature is not None and node.left is not None and node.right is not None
        node = node.left if row[node.feature] <= node.threshold else node.right
    return int(node.value.argmax())


def predict(node: Node, x: FloatArr) -> IntArr:
    return np.array([predict_one(node, row) for row in x], dtype=np.int_)


def test_298_recursive_tree_max_depth() -> None:
    rng = np.random.default_rng(1)
    x = rng.uniform(0, 1, size=(80, 2))
    y = ((x[:, 0] > 0.5) & (x[:, 1] > 0.5)).astype(np.int_)  # AND needs depth 2
    # depth 0: a single leaf predicting the majority class
    stump0 = build_tree(x, y, max_depth=0, n_classes=2)
    assert stump0.is_leaf and tree_depth(stump0) == 0
    assert predict_one(stump0, x[0]) == int(np.bincount(y).argmax())
    # Depth is capped at max_depth, whatever the data looks like
    for d in (1, 2, 5):
        assert tree_depth(build_tree(x, y, max_depth=d, n_classes=2)) <= d
    # Deeper trees fit the training data at least as well
    accs = [
        np.mean(predict(build_tree(x, y, max_depth=d, n_classes=2), x) == y) for d in (0, 1, 2)
    ]
    assert accs[0] <= accs[1] <= accs[2]
    # Root counts add up to the number of samples
    root = build_tree(x, y, max_depth=2, n_classes=2)
    assert root.n == 80 and root.value.sum() == 80


# AI Example 299: Tree accuracy on separable (non-XOR) data
def test_299_tree_accuracy_separable() -> None:
    rng = np.random.default_rng(2)
    x = rng.uniform(0, 1, size=(150, 2))
    # Axis-aligned rule: class 1 iff x0 > 0.4 and x1 < 0.7 (separable by two splits)
    y = ((x[:, 0] > 0.4) & (x[:, 1] < 0.7)).astype(np.int_)
    tree = build_tree(x, y, max_depth=2, n_classes=2)
    assert tree_depth(tree) == 2
    assert np.mean(predict(tree, x) == y) == pytest.approx(1.0)
    # Held-out data from the same rule is also classified almost perfectly
    xt = rng.uniform(0, 1, size=(200, 2))
    yt = ((xt[:, 0] > 0.4) & (xt[:, 1] < 0.7)).astype(np.int_)
    assert np.mean(predict(tree, xt) == yt) >= 0.95
    # A single split (depth 1) cannot represent the AND rule exactly
    shallow = build_tree(x, y, max_depth=1, n_classes=2)
    assert np.mean(predict(shallow, x) == y) < 1.0


# AI Example 300: Feature importance from accumulated impurity decrease
def feature_importance(root: Node, n_features: int) -> FloatArr:
    imp = np.zeros(n_features)
    stack = [root]
    while stack:
        node = stack.pop()
        if not node.is_leaf:
            assert node.feature is not None and node.left is not None and node.right is not None
            imp[node.feature] += node.decrease
            stack.extend([node.left, node.right])
    return imp / imp.sum()  # normalise so importances sum to 1


def test_300_feature_importance() -> None:
    rng = np.random.default_rng(4)
    n = 200
    signal = rng.uniform(0, 1, size=n)
    helper = rng.uniform(0, 1, size=n)
    noise = rng.uniform(0, 1, size=n)
    x = np.column_stack([signal, helper, noise])
    # Mostly determined by feature 0, with a smaller role for feature 1
    y = ((signal > 0.5) & (helper > 0.8)).astype(np.int_) | (signal > 0.9).astype(np.int_)
    tree = build_tree(x, y, max_depth=3, n_classes=2)
    imp = feature_importance(tree, 3)
    assert imp.sum() == pytest.approx(1.0)
    assert np.all(imp >= 0)
    assert imp.argmax() == 0  # the informative feature dominates
    assert imp[0] > imp[2]  # and beats the pure-noise column
    # Single-feature dependence: all importance goes to that feature
    y_simple = (signal > 0.5).astype(np.int_)
    imp_simple = feature_importance(build_tree(x, y_simple, max_depth=1, n_classes=2), 3)
    np.testing.assert_allclose(imp_simple, [1.0, 0.0, 0.0])

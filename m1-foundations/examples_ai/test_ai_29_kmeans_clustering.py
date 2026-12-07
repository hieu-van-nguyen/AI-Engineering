"""K-means clustering from scratch with numpy.

Topic: k-means++ initialisation, the assignment and update steps of Lloyd's
algorithm, convergence, empty clusters, reproducibility, silhouette score and
choosing k with the elbow method.
AI Examples 281-290.

K-means is the workhorse of unsupervised learning: customer segmentation,
colour quantisation, and building vocabularies of "visual words".
"""

import numpy as np
import pytest
from numpy.typing import NDArray

FloatArr = NDArray[np.float64]
IntArr = NDArray[np.int_]


def make_blobs(
    centers: list[tuple[float, float]], n_per: int, std: float, seed: int
) -> tuple[FloatArr, IntArr]:
    rng = np.random.default_rng(seed)
    xs = [rng.normal(c, std, size=(n_per, 2)) for c in centers]
    ys = [np.full(n_per, i, dtype=np.int_) for i in range(len(centers))]
    return np.vstack(xs), np.concatenate(ys)


def sq_dists(x: FloatArr, centers: FloatArr) -> FloatArr:
    """Squared Euclidean distance from every point to every center, shape (n, k)."""
    return ((x[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)


# AI Example 281: k-means++ style seeded initialisation (spread-out starting centers)
def kmeans_pp_init(x: FloatArr, k: int, seed: int) -> FloatArr:
    rng = np.random.default_rng(seed)
    centers = [x[rng.integers(len(x))]]
    for _ in range(k - 1):
        d2 = sq_dists(x, np.array(centers)).min(axis=1)
        # Sample the next center with probability proportional to squared distance,
        # so far-away points are likely picked and already-covered points never are.
        centers.append(x[rng.choice(len(x), p=d2 / d2.sum())])
    return np.array(centers)


def test_281_kmeans_pp_init() -> None:
    centers_true = [(0.0, 0.0), (50.0, 0.0), (0.0, 50.0)]
    x, y = make_blobs(centers_true, 30, 0.5, seed=0)
    init = kmeans_pp_init(x, 3, seed=42)
    assert init.shape == (3, 2)
    # Each initial center is an actual data point
    for c in init:
        assert np.any(np.all(x == c, axis=1))
    # On well-separated blobs, D^2 sampling lands one center in each blob
    nearest_blob = sq_dists(init, np.array(centers_true)).argmin(axis=1)
    assert sorted(nearest_blob.tolist()) == [0, 1, 2]
    # Seeded: same seed gives the same init
    np.testing.assert_array_equal(init, kmeans_pp_init(x, 3, seed=42))


# AI Example 282: Assignment step: each point joins its nearest center
def assign(x: FloatArr, centers: FloatArr) -> IntArr:
    return sq_dists(x, centers).argmin(axis=1)


def test_282_assignment_step() -> None:
    x = np.array([[0.0, 0.0], [1.0, 0.0], [9.0, 9.0], [10.0, 10.0]])
    centers = np.array([[0.0, 0.0], [10.0, 10.0]])
    labels = assign(x, centers)
    np.testing.assert_array_equal(labels, [0, 0, 1, 1])
    assert labels.dtype.kind == "i"
    # A point equidistant from both centers goes to the lower index (argmin picks the first)
    assert assign(np.array([[5.0, 5.0]]), centers)[0] == 0


# AI Example 283: Update step: each center moves to the mean of its members
def update(x: FloatArr, labels: IntArr, centers: FloatArr) -> FloatArr:
    new = centers.copy()
    for j in range(len(centers)):
        members = x[labels == j]
        if len(members):
            new[j] = members.mean(axis=0)
    return new


def test_283_update_step() -> None:
    x = np.array([[0.0, 0.0], [2.0, 0.0], [10.0, 10.0], [12.0, 14.0]])
    labels = np.array([0, 0, 1, 1])
    new = update(x, labels, np.zeros((2, 2)))
    np.testing.assert_allclose(new, [[1.0, 0.0], [11.0, 12.0]])
    # The mean minimises the sum of squared distances to the members
    members = x[:2]
    cost_at_mean = ((members - new[0]) ** 2).sum()
    cost_shifted = ((members - (new[0] + [0.3, 0.1])) ** 2).sum()
    assert cost_at_mean < cost_shifted


# AI Example 284: Full Lloyd loop with a convergence check and an iteration cap
def inertia(x: FloatArr, centers: FloatArr, labels: IntArr) -> float:
    return float(((x - centers[labels]) ** 2).sum())


def lloyd(
    x: FloatArr, centers: FloatArr, max_iter: int = 100, tol: float = 1e-10
) -> tuple[FloatArr, IntArr, list[float], int]:
    history: list[float] = []
    labels = assign(x, centers)
    n_iter = 0
    for n_iter in range(1, max_iter + 1):
        labels = assign(x, centers)
        history.append(inertia(x, centers, labels))
        new = update_with_reseed(x, labels, centers)
        shift = float(np.abs(new - centers).max())
        centers = new
        if shift <= tol:  # centers stopped moving: converged
            break
    labels = assign(x, centers)
    history.append(inertia(x, centers, labels))
    return centers, labels, history, n_iter


def update_with_reseed(x: FloatArr, labels: IntArr, centers: FloatArr) -> FloatArr:
    """Update step that also repairs empty clusters (see example 286)."""
    new = update(x, labels, centers)
    empty = [j for j in range(len(centers)) if not np.any(labels == j)]
    if empty:
        # Move each empty center onto the point currently worst served by its own center
        err = ((x - centers[labels]) ** 2).sum(axis=1)
        for j, idx in zip(empty, np.argsort(err)[::-1], strict=False):
            new[j] = x[idx]
    return new


def test_284_lloyd_converges() -> None:
    x, _ = make_blobs([(0.0, 0.0), (6.0, 6.0)], 25, 0.7, seed=1)
    init = x[[0, 1]]  # deliberately poor start: both seeds in the same blob
    centers, labels, history, n_iter = lloyd(x, init, max_iter=50)
    assert n_iter < 50  # converged before hitting the cap
    assert centers.shape == (2, 2)
    assert labels.shape == (50,)
    # Fixed point: one more assign/update changes nothing
    np.testing.assert_allclose(update(x, assign(x, centers), centers), centers)
    # Final centers sit near the true blob centers
    order = np.argsort(centers[:, 0])
    np.testing.assert_allclose(centers[order], [[0.0, 0.0], [6.0, 6.0]], atol=0.5)
    # Iteration cap is honoured even if we demand impossible precision
    _, _, _, capped = lloyd(x, init, max_iter=1, tol=-1.0)
    assert capped == 1


# AI Example 285: Inertia never increases from one Lloyd iteration to the next
def test_285_inertia_non_increasing() -> None:
    x, _ = make_blobs([(0, 0), (3, 3), (0, 4)], 40, 1.2, seed=3)  # overlapping blobs
    for seed in range(5):
        init = kmeans_pp_init(x, 3, seed=seed)
        _, _, history, _ = lloyd(x, init, max_iter=30)
        diffs = np.diff(history)
        # Both steps can only lower the objective: assignment (nearest) and update (mean)
        assert np.all(diffs <= 1e-9)
        assert history[-1] <= history[0]


# AI Example 286: Empty cluster handling: re-seed on the worst-served point
def test_286_empty_cluster_handling() -> None:
    x, _ = make_blobs([(0.0, 0.0), (5.0, 5.0)], 10, 0.3, seed=4)
    # The third center is so far away that no point will ever be assigned to it
    centers = np.array([[0.0, 0.0], [5.0, 5.0], [1000.0, 1000.0]])
    labels = assign(x, centers)
    assert not np.any(labels == 2)
    # Naive update leaves the dead center where it is (it would stay useless forever)
    np.testing.assert_allclose(update(x, labels, centers)[2], [1000.0, 1000.0])
    # Re-seeding moves it onto an actual data point, and no NaN appears
    fixed = update_with_reseed(x, labels, centers)
    assert np.all(np.isfinite(fixed))
    assert np.any(np.all(x == fixed[2], axis=1))
    # After the repaired step, every cluster owns at least one point
    final, final_labels, _, _ = lloyd(x, centers, max_iter=20)
    assert set(final_labels.tolist()) == {0, 1, 2}
    assert np.all(np.isfinite(final))


# AI Example 287: Reproducibility: the seed fully determines the result
def kmeans(x: FloatArr, k: int, seed: int, max_iter: int = 50) -> tuple[FloatArr, IntArr, float]:
    centers, labels, history, _ = lloyd(x, kmeans_pp_init(x, k, seed), max_iter=max_iter)
    return centers, labels, history[-1]


def test_287_reproducibility_with_seeds() -> None:
    x, _ = make_blobs([(0, 0), (4, 4), (0, 5)], 30, 1.0, seed=5)
    c1, l1, i1 = kmeans(x, 3, seed=7)
    c2, l2, i2 = kmeans(x, 3, seed=7)
    np.testing.assert_array_equal(c1, c2)
    np.testing.assert_array_equal(l1, l2)
    assert i1 == i2
    # Different seeds give different starting points (local optima can differ in practice)
    inits = [kmeans_pp_init(x, 3, seed=s) for s in range(5)]
    assert any(not np.array_equal(inits[0], other) for other in inits[1:])


# AI Example 288: Recovering 3 well-separated blobs (customer-segment style)
def test_288_recover_three_blobs() -> None:
    x, y = make_blobs([(0.0, 0.0), (10.0, 0.0), (5.0, 9.0)], 30, 0.6, seed=6)
    centers, labels, _ = kmeans(x, 3, seed=0)
    # Cluster ids are arbitrary, so check each true blob maps to exactly one cluster id
    mapped = []
    for blob in range(3):
        ids = np.unique(labels[y == blob])
        assert len(ids) == 1
        mapped.append(int(ids[0]))
    assert sorted(mapped) == [0, 1, 2]
    assert np.bincount(labels).tolist() == [30, 30, 30]


# AI Example 289: Silhouette score computed by hand on tiny 1-D data
def silhouette(x: FloatArr, labels: IntArr) -> float:
    d = np.sqrt(sq_dists(x, x))
    scores = []
    for i in range(len(x)):
        same = (labels == labels[i]) & (np.arange(len(x)) != i)
        if not same.any():
            scores.append(0.0)  # convention: singleton clusters score 0
            continue
        a = d[i, same].mean()  # cohesion: mean distance within own cluster
        b = min(  # separation: mean distance to the nearest other cluster
            d[i, labels == c].mean() for c in np.unique(labels) if c != labels[i]
        )
        scores.append((b - a) / max(a, b))
    return float(np.mean(scores))


def test_289_silhouette_by_hand() -> None:
    x = np.array([[0.0], [1.0], [10.0], [11.0]])
    labels = np.array([0, 0, 1, 1])
    # Points 0 and 3 (the outer ones): a = 1, b = 10.5, s = 9.5 / 10.5
    # Points 1 and 2 (the inner ones): a = 1, b = 9.5,  s = 8.5 / 9.5
    expected = ((10.5 - 1.0) / 10.5 + (9.5 - 1.0) / 9.5) / 2
    assert silhouette(x, labels) == pytest.approx(expected)
    # A bad labelling that mixes the groups scores much lower (negative here)
    bad = np.array([0, 1, 0, 1])
    assert silhouette(x, bad) < 0.0
    assert -1.0 <= silhouette(x, bad) <= silhouette(x, labels) <= 1.0
    # Singleton clusters contribute 0
    assert silhouette(np.array([[0.0], [5.0]]), np.array([0, 1])) == 0.0


# AI Example 290: Choosing k with the elbow: inertia decreases, then flattens after the true k
def best_inertia(x: FloatArr, k: int, n_init: int = 5) -> float:
    return min(kmeans(x, k, seed=s)[2] for s in range(n_init))


def test_290_elbow_values_decreasing() -> None:
    x, _ = make_blobs([(0.0, 0.0), (10.0, 0.0), (5.0, 9.0)], 30, 0.6, seed=8)
    inertias = np.array([best_inertia(x, k) for k in range(1, 7)])
    # More clusters can only fit the data better (with restarts to dodge bad local optima)
    assert np.all(np.diff(inertias) < 0)
    drops = -np.diff(inertias)  # drops[i] is the gain from going to k = i + 2
    # The elbow: going 2 -> 3 clusters gains far more than going 3 -> 4
    assert drops[1] > 10 * drops[2]
    # Inertia with k == n would be zero: every point its own center
    assert inertia(x, x, np.arange(len(x))) == 0.0

"""k-Nearest Neighbours and Naive Bayes classifiers from scratch with numpy.

Topic: k-NN classification and regression (choice of k, weighting, ties, feature
scaling), Gaussian and multinomial naive Bayes, and log-space arithmetic.
AI Examples 271-280.

Both families are classic baselines: k-NN is "memorise and compare", naive Bayes
is "count and multiply", and both are surprisingly strong on small datasets.
"""

import numpy as np
import pytest
from numpy.typing import NDArray

FloatArr = NDArray[np.float64]
IntArr = NDArray[np.int_]


def make_blobs(
    centers: list[tuple[float, float]], n_per: int, std: float, seed: int
) -> tuple[FloatArr, IntArr]:
    """Seeded Gaussian blobs: one cluster per center, label = center index."""
    rng = np.random.default_rng(seed)
    xs = [rng.normal(c, std, size=(n_per, 2)) for c in centers]
    ys = [np.full(n_per, i, dtype=np.int_) for i in range(len(centers))]
    return np.vstack(xs), np.concatenate(ys)


def pairwise_dist(a: FloatArr, b: FloatArr) -> FloatArr:
    # Broadcasting: (n,1,d) - (1,m,d) -> (n,m,d), then Euclidean norm over d
    return np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(axis=2))


class KNNClassifier:
    def __init__(self, k: int = 3, weighted: bool = False, eps: float = 1e-9) -> None:
        self.k = k
        self.weighted = weighted
        self.eps = eps
        self.x: FloatArr = np.empty((0, 0))
        self.y: IntArr = np.empty(0, dtype=np.int_)

    def fit(self, x: FloatArr, y: IntArr) -> "KNNClassifier":
        self.x, self.y = x, y  # k-NN "training" is just storing the data
        return self

    def predict(self, x: FloatArr) -> IntArr:
        dist = pairwise_dist(x, self.x)
        order = np.argsort(dist, axis=1, kind="stable")[:, : self.k]
        n_classes = int(self.y.max()) + 1
        preds = np.empty(len(x), dtype=np.int_)
        for i, idx in enumerate(order):
            w = 1.0 / (dist[i, idx] + self.eps) if self.weighted else np.ones(len(idx))
            votes = np.bincount(self.y[idx], weights=w, minlength=n_classes)
            best = np.flatnonzero(votes == votes.max())
            if len(best) == 1:
                preds[i] = best[0]
            else:
                # Tie: the class owning the nearest neighbour among the tied classes wins
                preds[i] = next(self.y[j] for j in idx if self.y[j] in best)
        return preds


# AI Example 271: k-NN classifier from scratch (majority vote of the k nearest points)
def test_271_knn_classifier() -> None:
    x = np.array([[0.0, 0.0], [0.1, 0.0], [0.0, 0.1], [5.0, 5.0], [5.1, 5.0], [5.0, 5.1]])
    y = np.array([0, 0, 0, 1, 1, 1])
    model = KNNClassifier(k=3).fit(x, y)
    queries = np.array([[0.2, 0.2], [4.8, 4.9], [2.0, 2.0]])
    preds = model.predict(queries)
    assert preds.shape == (3,)
    np.testing.assert_array_equal(preds[:2], [0, 1])
    # (2,2) is closer to the first cluster than to the second
    assert preds[2] == 0
    # Distance matrix has one row per query and one column per training point
    assert pairwise_dist(queries, x).shape == (3, 6)


# AI Example 272: Effect of k: k=1 memorises noise, k=n collapses to the majority class
def test_272_effect_of_k() -> None:
    x, y = make_blobs([(0.0, 0.0), (2.0, 2.0)], 30, 1.0, seed=1)
    # Unequal class sizes so that k=n has a clear majority
    keep = np.concatenate([np.arange(30), np.arange(30, 45)])
    x, y = x[keep], y[keep]
    train_acc_1 = np.mean(KNNClassifier(k=1).fit(x, y).predict(x) == y)
    # With k=1 every training point is its own nearest neighbour: perfect (overfit) accuracy
    assert train_acc_1 == 1.0
    # With k = n every query sees the whole dataset, so the majority class always wins
    preds_all = KNNClassifier(k=len(x)).fit(x, y).predict(x)
    assert set(preds_all.tolist()) == {0}
    assert np.mean(preds_all == y) == pytest.approx(30 / 45)
    # Overlapping classes: a moderate k should generalise at least about as well as k=1
    xt, yt = make_blobs([(0.0, 0.0), (2.0, 2.0)], 100, 1.0, seed=2)
    acc_1 = np.mean(KNNClassifier(k=1).fit(x, y).predict(xt) == yt)
    acc_9 = np.mean(KNNClassifier(k=9).fit(x, y).predict(xt) == yt)
    assert acc_9 >= acc_1 - 0.05


# AI Example 273: Distance-weighted voting lets one very close neighbour outvote several far ones
def test_273_distance_weighted_voting() -> None:
    x = np.array([[0.1, 0.0], [3.0, 0.0], [3.1, 0.0], [3.2, 0.0]])
    y = np.array([1, 0, 0, 0])
    query = np.array([[0.0, 0.0]])
    plain = KNNClassifier(k=4).fit(x, y).predict(query)
    weighted = KNNClassifier(k=4, weighted=True).fit(x, y).predict(query)
    assert plain[0] == 0  # three far votes beat one near vote
    assert weighted[0] == 1  # 1/0.1 = 10 beats 3 * (1/3) = 1


# AI Example 274: Tie breaking: k=2 with one vote each falls back to the nearest neighbour
def test_274_tie_breaking() -> None:
    x = np.array([[1.0, 0.0], [-2.0, 0.0]])
    y = np.array([0, 1])
    model = KNNClassifier(k=2).fit(x, y)
    # Votes are 1-1; the nearest neighbour decides, so the result depends on position
    assert model.predict(np.array([[0.5, 0.0]]))[0] == 0
    assert model.predict(np.array([[-1.5, 0.0]]))[0] == 1
    # Using an odd k is the other standard remedy for binary problems: no tie possible
    x3 = np.vstack([x, [[2.0, 0.0]]])
    y3 = np.array([0, 1, 0])
    assert KNNClassifier(k=3).fit(x3, y3).predict(np.array([[-1.5, 0.0]]))[0] == 0


# AI Example 275: Feature scaling matters for distance-based models
def standardize(x: FloatArr, mean: FloatArr, std: FloatArr) -> FloatArr:
    return (x - mean) / std


def test_275_feature_scaling_impact() -> None:
    rng = np.random.default_rng(5)

    def sample(n: int) -> tuple[FloatArr, IntArr]:
        y = rng.integers(0, 2, size=n)
        informative = y * 2.0 + rng.normal(0, 0.4, size=n)  # scale ~1, class-dependent
        income = rng.normal(50_000, 20_000, size=n)  # scale ~1e4, pure noise
        return np.column_stack([informative, income]), y

    xtr, ytr = sample(100)
    xte, yte = sample(100)
    raw_acc = np.mean(KNNClassifier(k=5).fit(xtr, ytr).predict(xte) == yte)
    mean, std = xtr.mean(axis=0), xtr.std(axis=0)  # statistics from TRAIN only
    scaled = KNNClassifier(k=5).fit(standardize(xtr, mean, std), ytr)
    scaled_acc = np.mean(scaled.predict(standardize(xte, mean, std)) == yte)
    # The huge-scale noise feature dominates the raw distances
    assert raw_acc < 0.75
    assert scaled_acc > 0.85
    assert scaled_acc > raw_acc + 0.1


# AI Example 276: k-NN regression predicts the mean target of the neighbours
def knn_regress(x_train: FloatArr, y_train: FloatArr, x_query: FloatArr, k: int) -> FloatArr:
    dist = pairwise_dist(x_query, x_train)
    idx = np.argsort(dist, axis=1, kind="stable")[:, :k]
    return y_train[idx].mean(axis=1)


def test_276_knn_regression() -> None:
    x = np.linspace(0, 2 * np.pi, 40)[:, None]
    y = np.sin(x[:, 0])
    # k=1 reproduces the training targets exactly
    np.testing.assert_allclose(knn_regress(x, y, x, k=1), y)
    # k=3 on an interior training point averages it with its two neighbours
    pred = knn_regress(x, y, x[10:11], k=3)
    np.testing.assert_allclose(pred, y[9:12].mean(keepdims=True))
    # Between the points, predictions follow the curve closely, and are piecewise constant
    xq = np.array([[1.0], [2.0], [4.0]])
    np.testing.assert_allclose(knn_regress(x, y, xq, k=3), np.sin(xq[:, 0]), atol=0.1)
    # Predictions can never leave the range of training targets
    assert knn_regress(x, y, np.array([[100.0]]), k=3)[0] <= y.max()


# AI Example 277: Gaussian naive Bayes: per-class priors, means and variances
class GaussianNB:
    def __init__(self, var_smoothing: float = 1e-9) -> None:
        self.var_smoothing = var_smoothing
        self.classes: IntArr = np.empty(0, dtype=np.int_)
        self.log_prior: FloatArr = np.empty(0)
        self.mean: FloatArr = np.empty((0, 0))
        self.var: FloatArr = np.empty((0, 0))

    def fit(self, x: FloatArr, y: IntArr) -> "GaussianNB":
        self.classes = np.unique(y)
        self.log_prior = np.log(np.array([np.mean(y == c) for c in self.classes]))
        self.mean = np.array([x[y == c].mean(axis=0) for c in self.classes])
        self.var = np.array([x[y == c].var(axis=0) for c in self.classes]) + self.var_smoothing
        return self

    def log_joint(self, x: FloatArr) -> FloatArr:
        # log p(c) + sum_j log N(x_j | mean_cj, var_cj): the "naive" independence assumption
        diff = x[:, None, :] - self.mean[None, :, :]
        ll = -0.5 * (np.log(2 * np.pi * self.var)[None] + diff**2 / self.var[None])
        return self.log_prior[None, :] + ll.sum(axis=2)

    def predict(self, x: FloatArr) -> IntArr:
        return self.classes[np.argmax(self.log_joint(x), axis=1)]


def test_277_gaussian_naive_bayes() -> None:
    x = np.array([[1.0, 10.0], [2.0, 12.0], [3.0, 14.0], [10.0, 0.0], [12.0, 2.0]])
    y = np.array([0, 0, 0, 1, 1])
    model = GaussianNB().fit(x, y)
    np.testing.assert_allclose(np.exp(model.log_prior), [0.6, 0.4])
    np.testing.assert_allclose(model.mean, [[2.0, 12.0], [11.0, 1.0]])
    np.testing.assert_allclose(model.var, [[2 / 3, 8 / 3], [1.0, 1.0]], atol=1e-6)
    np.testing.assert_array_equal(model.predict(np.array([[2.5, 13.0], [11.0, 1.0]])), [0, 1])
    assert model.log_joint(x).shape == (5, 2)
    np.testing.assert_array_equal(model.predict(x), y)


# AI Example 278: Multinomial naive Bayes with Laplace smoothing on a tiny text corpus
class MultinomialNB:
    def __init__(self, alpha: float = 1.0) -> None:
        self.alpha = alpha
        self.vocab: dict[str, int] = {}
        self.log_prior: FloatArr = np.empty(0)
        self.log_lik: FloatArr = np.empty((0, 0))

    def _counts(self, docs: list[str]) -> FloatArr:
        m = np.zeros((len(docs), len(self.vocab)))
        for i, doc in enumerate(docs):
            for word in doc.split():
                if word in self.vocab:  # unseen words are ignored at prediction time
                    m[i, self.vocab[word]] += 1
        return m

    def fit(self, docs: list[str], labels: list[int]) -> "MultinomialNB":
        self.vocab = {w: i for i, w in enumerate(sorted({w for d in docs for w in d.split()}))}
        counts = self._counts(docs)
        y = np.array(labels)
        classes = np.unique(y)
        self.log_prior = np.log(np.array([np.mean(y == c) for c in classes]))
        word_counts = np.array([counts[y == c].sum(axis=0) for c in classes])
        # Laplace smoothing: add alpha to every word count so no probability is exactly 0
        smoothed = word_counts + self.alpha
        self.log_lik = np.log(smoothed / smoothed.sum(axis=1, keepdims=True))
        return self

    def predict(self, docs: list[str]) -> list[int]:
        scores = self.log_prior[None, :] + self._counts(docs) @ self.log_lik.T
        return [int(i) for i in scores.argmax(axis=1)]


def test_278_multinomial_nb_laplace() -> None:
    docs = ["win money now", "free money offer", "meeting at noon", "project meeting notes"]
    labels = [1, 1, 0, 0]  # 1 = spam
    model = MultinomialNB(alpha=1.0).fit(docs, labels)
    assert model.predict(["free money", "meeting notes"]) == [1, 0]
    # Likelihood rows are proper distributions over the vocabulary
    np.testing.assert_allclose(np.exp(model.log_lik).sum(axis=1), 1.0)
    # "money" never appears in ham, but smoothing keeps its probability positive:
    money = model.vocab["money"]
    assert np.exp(model.log_lik[0, money]) == pytest.approx(1 / (6 + len(model.vocab)))
    # Without smoothing (alpha=0) that likelihood is exactly zero (log = -inf)
    with np.errstate(divide="ignore"):
        hard = MultinomialNB(alpha=0.0).fit(docs, labels)
    assert np.isneginf(hard.log_lik[0, money])


# AI Example 279: Log-probabilities avoid numerical underflow
def test_279_log_probs_avoid_underflow() -> None:
    # 400 tokens, each with likelihood 1e-3 under class A and 2e-3 under class B
    p_a = np.full(400, 1e-3)
    p_b = np.full(400, 2e-3)
    # Direct products underflow: 1e-1200 is below the smallest float64 (~5e-324)
    assert np.prod(p_a) == 0.0
    assert np.prod(p_b) == 0.0  # both zero, so the classes cannot be told apart
    # In log space the same quantities are ordinary numbers
    log_a, log_b = np.log(p_a).sum(), np.log(p_b).sum()
    assert log_a == pytest.approx(400 * np.log(1e-3))
    assert log_b > log_a  # class B is correctly preferred
    assert log_b - log_a == pytest.approx(400 * np.log(2))
    # logsumexp trick to normalise: subtract the max before exponentiating
    logits = np.array([log_a, log_b])
    probs = np.exp(logits - logits.max())
    probs /= probs.sum()
    assert probs[1] == pytest.approx(1.0)
    assert probs.sum() == pytest.approx(1.0)


# AI Example 280: Accuracy on seeded blobs must clear a threshold for both classifiers
@pytest.mark.parametrize("model_name", ["knn", "gnb"])
def test_280_blobs_accuracy_threshold(model_name: str) -> None:
    centers = [(0.0, 0.0), (4.0, 4.0), (0.0, 5.0)]
    xtr, ytr = make_blobs(centers, 40, 0.8, seed=10)
    xte, yte = make_blobs(centers, 20, 0.8, seed=11)
    model = KNNClassifier(k=5) if model_name == "knn" else GaussianNB()
    acc = float(np.mean(model.fit(xtr, ytr).predict(xte) == yte))
    assert acc >= 0.9

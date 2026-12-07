"""Classification metrics from scratch with numpy.

Topic: confusion matrices, accuracy, precision/recall/F1, averaging strategies,
ROC/AUC, precision-recall trade-offs, log-loss, balanced accuracy and top-k accuracy.
AI Examples 251-260.

Every metric here is what you would normally import from a library; writing it
by hand shows exactly what the number means when you read a model report.
"""

import numpy as np
import pytest
from numpy.typing import NDArray

IntArr = NDArray[np.int_]
FloatArr = NDArray[np.float64]


# AI Example 251: Confusion matrix by hand (rows = true class, columns = predicted class)
def confusion_matrix(y_true: IntArr, y_pred: IntArr, n_classes: int) -> IntArr:
    cm = np.zeros((n_classes, n_classes), dtype=np.int_)
    # np.add.at handles repeated (row, col) pairs correctly, unlike cm[t, p] += 1
    np.add.at(cm, (y_true, y_pred), 1)
    return cm


def test_251_confusion_matrix() -> None:
    y_true = np.array([0, 0, 1, 1, 2, 2, 2, 1])
    y_pred = np.array([0, 1, 1, 1, 2, 0, 2, 2])
    cm = confusion_matrix(y_true, y_pred, 3)
    expected = np.array([[1, 1, 0], [0, 2, 1], [1, 0, 2]])
    np.testing.assert_array_equal(cm, expected)
    # Every sample lands in exactly one cell
    assert cm.sum() == len(y_true)
    # Row sums are the true class counts
    np.testing.assert_array_equal(cm.sum(axis=1), np.bincount(y_true))


# AI Example 252: Accuracy = trace(confusion matrix) / total
def accuracy(y_true: IntArr, y_pred: IntArr) -> float:
    return float(np.mean(y_true == y_pred))


def test_252_accuracy() -> None:
    y_true = np.array([0, 0, 1, 1, 2, 2, 2, 1])
    y_pred = np.array([0, 1, 1, 1, 2, 0, 2, 2])
    acc = accuracy(y_true, y_pred)
    assert acc == pytest.approx(5 / 8)
    cm = confusion_matrix(y_true, y_pred, 3)
    assert acc == pytest.approx(np.trace(cm) / cm.sum())


# AI Example 253: Binary precision, recall and F1 (spam filter style)
def binary_prf(y_true: IntArr, y_pred: IntArr) -> tuple[float, float, float]:
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))
    precision = tp / (tp + fp)
    recall = tp / (tp + fn)
    f1 = 2 * precision * recall / (precision + recall)  # harmonic mean
    return precision, recall, f1


def test_253_binary_precision_recall_f1() -> None:
    y_true = np.array([1, 1, 1, 1, 0, 0, 0, 0, 0, 0])
    y_pred = np.array([1, 1, 1, 0, 1, 0, 0, 0, 0, 0])
    p, r, f1 = binary_prf(y_true, y_pred)
    # tp=3, fp=1, fn=1
    assert p == pytest.approx(0.75)
    assert r == pytest.approx(0.75)
    assert f1 == pytest.approx(0.75)
    # F1 equals 2TP / (2TP + FP + FN)
    assert f1 == pytest.approx(2 * 3 / (2 * 3 + 1 + 1))


# AI Example 254: Macro vs micro vs weighted averaging for multiclass
def per_class_prf(cm: IntArr) -> tuple[FloatArr, FloatArr, FloatArr]:
    tp = np.diag(cm).astype(np.float64)
    pred_counts = cm.sum(axis=0).astype(np.float64)
    true_counts = cm.sum(axis=1).astype(np.float64)
    precision = tp / pred_counts
    recall = tp / true_counts
    denom = precision + recall
    # Classes never predicted correctly give 0/0; define their F1 as 0 without warnings
    f1 = np.divide(2 * precision * recall, denom, out=np.zeros_like(denom), where=denom > 0)
    return precision, recall, f1


def averaged_f1(cm: IntArr) -> dict[str, float]:
    _, _, f1 = per_class_prf(cm)
    support = cm.sum(axis=1).astype(np.float64)
    # Micro: pool TP/FP/FN across classes first; in single-label multiclass it equals accuracy
    micro = float(np.trace(cm) / cm.sum())
    return {
        "macro": float(f1.mean()),  # every class counts equally
        "weighted": float(np.average(f1, weights=support)),  # classes weighted by support
        "micro": micro,
    }


def test_254_macro_micro_weighted() -> None:
    # Imbalanced 3-class problem: class 0 is big and easy, class 2 is small and hard
    cm = np.array([[50, 0, 0], [5, 8, 2], [4, 1, 0]])
    avg = averaged_f1(cm)
    assert avg["micro"] == pytest.approx(58 / 70)
    # Macro punishes the failing rare class more than weighted does
    assert avg["macro"] < avg["weighted"]
    assert avg["macro"] < avg["micro"]
    p, r, f1 = per_class_prf(cm)
    assert f1[2] == 0.0  # class 2 never correctly predicted
    assert avg["macro"] == pytest.approx(f1.mean())
    np.testing.assert_allclose(p[0], 50 / 59)
    np.testing.assert_allclose(r[0], 1.0)


# AI Example 255: Division-by-zero handling in precision (model predicts no positives)
def safe_precision(y_true: IntArr, y_pred: IntArr, zero_division: float = 0.0) -> float:
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    predicted_pos = int(np.sum(y_pred == 1))
    if predicted_pos == 0:
        # No positive predictions: precision is undefined, so return a chosen convention
        return zero_division
    return tp / predicted_pos


@pytest.mark.parametrize("zero_division", [0.0, 1.0])
def test_255_precision_zero_division(zero_division: float) -> None:
    y_true = np.array([1, 0, 1, 0])
    all_negative = np.zeros(4, dtype=np.int_)
    assert safe_precision(y_true, all_negative, zero_division) == zero_division
    # With at least one positive prediction the convention is ignored
    assert safe_precision(y_true, np.array([1, 0, 0, 0]), zero_division) == 1.0


# AI Example 256: ROC points and AUC via the rank statistic (Mann-Whitney)
def roc_points(y_true: IntArr, scores: FloatArr) -> tuple[FloatArr, FloatArr]:
    thresholds = np.unique(scores)[::-1]  # strictest threshold first
    n_pos = y_true.sum()
    n_neg = len(y_true) - n_pos
    tpr = [0.0]
    fpr = [0.0]
    for t in thresholds:
        pred = scores >= t
        tpr.append(float(np.sum(pred & (y_true == 1)) / n_pos))
        fpr.append(float(np.sum(pred & (y_true == 0)) / n_neg))
    return np.array(fpr), np.array(tpr)


def auc_rank(y_true: IntArr, scores: FloatArr) -> float:
    pos = scores[y_true == 1]
    neg = scores[y_true == 0]
    # P(random positive scores higher than random negative); ties count half
    greater = (pos[:, None] > neg[None, :]).mean()
    ties = (pos[:, None] == neg[None, :]).mean()
    return float(greater + 0.5 * ties)


def test_256_roc_auc_rank_statistic() -> None:
    # Classic textbook example with known AUC of 0.75
    y = np.array([0, 0, 1, 1])
    s = np.array([0.1, 0.4, 0.35, 0.8])
    assert auc_rank(y, s) == pytest.approx(0.75)
    fpr, tpr = roc_points(y, s)
    assert np.trapezoid(tpr, fpr) == pytest.approx(0.75)
    # Curve starts at (0,0), ends at (1,1) and is monotone non-decreasing
    assert (fpr[0], tpr[0]) == (0.0, 0.0)
    assert (fpr[-1], tpr[-1]) == (1.0, 1.0)
    assert np.all(np.diff(fpr) >= 0) and np.all(np.diff(tpr) >= 0)
    # Data with tied scores: both methods still agree
    y2 = np.array([0, 1, 0, 1, 1, 0, 1, 0])
    s2 = np.array([0.2, 0.7, 0.5, 0.5, 0.9, 0.3, 0.5, 0.1])
    fpr2, tpr2 = roc_points(y2, s2)
    assert np.trapezoid(tpr2, fpr2) == pytest.approx(auc_rank(y2, s2))


# AI Example 257: Precision-recall trade-off as the decision threshold rises
def pr_over_thresholds(
    y_true: IntArr, scores: FloatArr, thresholds: FloatArr
) -> tuple[FloatArr, FloatArr]:
    precisions, recalls = [], []
    for t in thresholds:
        pred = scores >= t
        tp = np.sum(pred & (y_true == 1))
        precisions.append(tp / pred.sum() if pred.sum() else 1.0)  # convention: no preds -> 1
        recalls.append(tp / y_true.sum())
    return np.array(precisions), np.array(recalls)


def test_257_precision_recall_tradeoff() -> None:
    rng = np.random.default_rng(7)
    y = np.concatenate([np.ones(50, dtype=np.int_), np.zeros(50, dtype=np.int_)])
    # Positives score higher on average, but the classes overlap
    scores = np.concatenate([rng.normal(0.65, 0.15, 50), rng.normal(0.35, 0.15, 50)])
    thresholds = np.linspace(0.0, 1.0, 11)
    precision, recall = pr_over_thresholds(y, scores, thresholds)
    # Raising the threshold can only drop predictions, so recall never increases
    assert np.all(np.diff(recall) <= 1e-12)
    assert recall[0] == pytest.approx(1.0)  # threshold 0: everything predicted positive
    assert precision[0] == pytest.approx(0.5)  # equals the base rate
    # A strict threshold buys precision at the cost of recall
    assert precision[7] > precision[0]
    assert recall[7] < recall[0]


# AI Example 258: Binary log-loss (cross-entropy) punishes confident mistakes
def log_loss(y_true: IntArr, p: FloatArr, eps: float = 1e-15) -> float:
    p = np.clip(p, eps, 1 - eps)  # avoid log(0) = -inf
    return float(-np.mean(y_true * np.log(p) + (1 - y_true) * np.log(1 - p)))


def test_258_log_loss() -> None:
    y = np.array([1, 0, 1, 0])
    good = np.array([0.9, 0.1, 0.8, 0.2])
    unsure = np.full(4, 0.5)
    confident_wrong = np.array([0.01, 0.99, 0.01, 0.99])
    assert log_loss(y, unsure) == pytest.approx(np.log(2))
    assert log_loss(y, good) == pytest.approx(-(np.log(0.9) * 2 + np.log(0.8) * 2) / 4)
    assert log_loss(y, good) < log_loss(y, unsure) < log_loss(y, confident_wrong)
    # Hard 0/1 probabilities that are wrong give a large but finite loss thanks to clipping
    hard_wrong = log_loss(np.array([1]), np.array([0.0]))
    assert np.isfinite(hard_wrong)
    assert hard_wrong == pytest.approx(-np.log(1e-15))


# AI Example 259: Balanced accuracy exposes the accuracy paradox on imbalanced data (fraud)
def balanced_accuracy(y_true: IntArr, y_pred: IntArr, n_classes: int) -> float:
    cm = confusion_matrix(y_true, y_pred, n_classes)
    recalls = np.diag(cm) / cm.sum(axis=1)  # per-class recall
    return float(recalls.mean())


def test_259_balanced_accuracy_paradox() -> None:
    y_true = np.array([0] * 95 + [1] * 5)
    always_legit = np.zeros(100, dtype=np.int_)
    # Predicting "not fraud" every time looks great by plain accuracy...
    assert accuracy(y_true, always_legit) == pytest.approx(0.95)
    # ...but balanced accuracy reveals it is no better than chance
    assert balanced_accuracy(y_true, always_legit, 2) == pytest.approx(0.5)
    # A model that catches 4 of 5 frauds with a few false alarms is rated higher
    y_pred = always_legit.copy()
    y_pred[[95, 96, 97, 98]] = 1
    y_pred[[0, 1, 2, 3, 4, 5]] = 1  # six false alarms
    assert accuracy(y_true, y_pred) < 0.95
    assert balanced_accuracy(y_true, y_pred, 2) == pytest.approx((89 / 95 + 4 / 5) / 2)
    assert balanced_accuracy(y_true, y_pred, 2) > 0.5


# AI Example 260: Top-k accuracy (e.g. ImageNet top-5) from class scores
def top_k_accuracy(y_true: IntArr, scores: FloatArr, k: int) -> float:
    # argsort ascending, so the last k columns are the k highest-scoring classes
    top_k = np.argsort(scores, axis=1)[:, -k:]
    hits = (top_k == y_true[:, None]).any(axis=1)
    return float(hits.mean())


def test_260_top_k_accuracy() -> None:
    scores = np.array(
        [
            [0.6, 0.3, 0.1, 0.0],  # true 0 -> rank 1
            [0.1, 0.2, 0.3, 0.4],  # true 2 -> rank 2
            [0.4, 0.3, 0.2, 0.1],  # true 3 -> rank 4
            [0.1, 0.5, 0.3, 0.1],  # true 2 -> rank 2
        ]
    )
    y = np.array([0, 2, 3, 2])
    assert top_k_accuracy(y, scores, 1) == pytest.approx(0.25)
    assert top_k_accuracy(y, scores, 2) == pytest.approx(0.75)
    assert top_k_accuracy(y, scores, 4) == pytest.approx(1.0)
    # top-1 equals ordinary accuracy of the argmax prediction
    assert top_k_accuracy(y, scores, 1) == pytest.approx(accuracy(y, scores.argmax(axis=1)))
    # Top-k accuracy is monotone non-decreasing in k
    vals = [top_k_accuracy(y, scores, k) for k in range(1, 5)]
    assert vals == sorted(vals)

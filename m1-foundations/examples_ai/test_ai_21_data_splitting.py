"""Data splitting for ML evaluation: train/test, stratified, k-fold, time-series, group splits.

AI Examples 201-210.

Run with: pytest m1-foundations/examples_ai/test_ai_21_data_splitting.py -q
"""

from collections.abc import Iterator

import numpy as np
import pytest
from numpy.typing import NDArray

IntArray = NDArray[np.int64]
FloatArray = NDArray[np.float64]


# AI Example 201: Train/test split with a seeded permutation
def train_test_split_idx(n: int, test_fraction: float, seed: int) -> tuple[IntArray, IntArray]:
    """Return (train_idx, test_idx) by shuffling 0..n-1 with a seeded RNG."""
    rng = np.random.default_rng(seed)
    perm = rng.permutation(n)
    n_test = int(round(n * test_fraction))
    return perm[n_test:], perm[:n_test]


def test_201_train_test_split_seeded_permutation() -> None:
    train, test = train_test_split_idx(100, 0.2, seed=0)
    assert len(train) == 80
    assert len(test) == 20
    # Every row is used exactly once: the two index sets partition 0..99
    np.testing.assert_array_equal(np.sort(np.concatenate([train, test])), np.arange(100))
    # Same seed -> same split (the foundation of reproducible experiments)
    train2, test2 = train_test_split_idx(100, 0.2, seed=0)
    np.testing.assert_array_equal(train, train2)
    np.testing.assert_array_equal(test, test2)


# AI Example 202: Stratified split preserving class ratios
def stratified_split_idx(
    y: IntArray, test_fraction: float, seed: int
) -> tuple[IntArray, IntArray]:
    """Split each class separately so train and test keep the same class proportions."""
    rng = np.random.default_rng(seed)
    train_parts: list[IntArray] = []
    test_parts: list[IntArray] = []
    for cls in np.unique(y):
        idx = rng.permutation(np.flatnonzero(y == cls))
        n_test = int(round(len(idx) * test_fraction))
        test_parts.append(idx[:n_test])
        train_parts.append(idx[n_test:])
    return np.concatenate(train_parts), np.concatenate(test_parts)


def test_202_stratified_split_preserves_ratios() -> None:
    y = np.array([0] * 90 + [1] * 10, dtype=np.int64)  # 90/10 imbalance
    train, test = stratified_split_idx(y, 0.2, seed=1)
    # A plain random split of 20 rows could easily contain zero positives;
    # stratification guarantees 10% positives in each side.
    assert np.mean(y[train] == 1) == pytest.approx(0.10)
    assert np.mean(y[test] == 1) == pytest.approx(0.10)
    assert len(test) == 20
    assert set(train).isdisjoint(set(test))


# AI Example 203: K-fold index generator
def kfold_indices(n: int, k: int, seed: int) -> Iterator[tuple[IntArray, IntArray]]:
    """Yield (train_idx, val_idx) for each of k folds over a shuffled index range."""
    perm = np.random.default_rng(seed).permutation(n)
    folds = np.array_split(perm, k)  # handles n not divisible by k
    for i, val in enumerate(folds):
        train = np.concatenate([f for j, f in enumerate(folds) if j != i])
        yield train, val


def test_203_kfold_index_generator() -> None:
    splits = list(kfold_indices(10, 3, seed=0))
    assert len(splits) == 3
    all_val = np.concatenate([val for _, val in splits])
    # Each sample is validated exactly once across the folds
    np.testing.assert_array_equal(np.sort(all_val), np.arange(10))
    for train, val in splits:
        assert set(train).isdisjoint(set(val))
        assert len(train) + len(val) == 10
    # Fold sizes differ by at most one (10 = 4 + 3 + 3)
    assert sorted(len(val) for _, val in splits) == [3, 3, 4]


# AI Example 204: Leave-one-out cross-validation
def leave_one_out(n: int) -> Iterator[tuple[IntArray, IntArray]]:
    """Each sample is the validation set once; useful for very small datasets."""
    for i in range(n):
        yield np.delete(np.arange(n), i), np.array([i], dtype=np.int64)


def test_204_leave_one_out() -> None:
    splits = list(leave_one_out(5))
    assert len(splits) == 5  # n folds for n samples
    for i, (train, val) in enumerate(splits):
        assert val.tolist() == [i]
        assert i not in train
        assert len(train) == 4
    # LOO is k-fold with k == n
    assert len(list(kfold_indices(5, 5, seed=0))) == 5


# AI Example 205: Time-series split without leakage
def time_series_split(n: int, n_splits: int) -> Iterator[tuple[IntArray, IntArray]]:
    """Expanding-window split: train on the past, validate on the block right after it."""
    block = n // (n_splits + 1)
    for i in range(1, n_splits + 1):
        train_end = block * i
        yield np.arange(train_end), np.arange(train_end, min(train_end + block, n))


def test_205_time_series_split_no_future_leakage() -> None:
    splits = list(time_series_split(20, 3))
    assert len(splits) == 3
    for train, val in splits:
        # Never train on data that happens after the validation window
        assert train.max() < val.min()
    # Training window grows with each split
    sizes = [len(train) for train, _ in splits]
    assert sizes == sorted(sizes)
    assert sizes == [5, 10, 15]
    # Shuffled k-fold, by contrast, mixes past and future for forecasting data
    leaky = [bool(train.max() > val.min()) for train, val in kfold_indices(20, 4, seed=0)]
    assert any(leaky)


# AI Example 206: Group split so groups never straddle train/test
def group_split(groups: IntArray, test_fraction: float, seed: int) -> tuple[IntArray, IntArray]:
    """Assign whole groups (e.g. patients, users) to either train or test."""
    rng = np.random.default_rng(seed)
    unique = rng.permutation(np.unique(groups))
    n_test_groups = max(1, int(round(len(unique) * test_fraction)))
    test_groups = unique[:n_test_groups]
    mask = np.isin(groups, test_groups)
    return np.flatnonzero(~mask), np.flatnonzero(mask)


def test_206_group_split_keeps_groups_together() -> None:
    # 10 patients with 5 scans each; scans of one patient are highly correlated
    groups = np.repeat(np.arange(10), 5)
    train, test = group_split(groups, 0.3, seed=3)
    assert set(groups[train]).isdisjoint(set(groups[test]))
    assert len(set(groups[test])) == 3
    assert len(train) + len(test) == 50


# AI Example 207: Detecting leakage via set intersection
def find_leakage(train_ids: list[str], test_ids: list[str]) -> set[str]:
    """Identifiers that appear on both sides of a split (duplicates leak the answer)."""
    return set(train_ids) & set(test_ids)


def test_207_detect_leakage_with_set_intersection() -> None:
    train_ids = ["a", "b", "c", "d"]
    clean_test = ["e", "f"]
    leaky_test = ["d", "e"]
    assert find_leakage(train_ids, clean_test) == set()
    assert find_leakage(train_ids, leaky_test) == {"d"}
    # A seeded split of unique ids must always be leak-free
    ids = [f"id{i}" for i in range(30)]
    train_idx, test_idx = train_test_split_idx(30, 0.3, seed=5)
    assert find_leakage([ids[i] for i in train_idx], [ids[i] for i in test_idx]) == set()


# AI Example 208: Class imbalance counts
def class_counts(y: IntArray) -> IntArray:
    """Number of samples per class label (labels must be 0..K-1)."""
    return np.bincount(y)


def test_208_class_imbalance_counts() -> None:
    y = np.array([0, 0, 0, 0, 0, 0, 0, 1, 1, 2], dtype=np.int64)
    counts = class_counts(y)
    np.testing.assert_array_equal(counts, [7, 2, 1])
    proportions = counts / counts.sum()
    np.testing.assert_allclose(proportions, [0.7, 0.2, 0.1])
    # A majority-class predictor already scores 70% accuracy: beware plain accuracy
    assert proportions.max() == pytest.approx(0.7)
    # Inverse-frequency class weights are a common remedy
    weights = counts.sum() / (len(counts) * counts)
    assert weights[2] > weights[1] > weights[0]


# AI Example 209: Shuffling features and labels together
def shuffle_together(
    x: FloatArray, y: IntArray, seed: int
) -> tuple[FloatArray, IntArray]:
    """Apply one shared permutation so row i of X still matches label i."""
    perm = np.random.default_rng(seed).permutation(len(x))
    return x[perm], y[perm]


def test_209_shuffle_features_and_labels_together() -> None:
    x = np.arange(20, dtype=np.float64).reshape(10, 2)
    y = (x[:, 0] // 2).astype(np.int64)  # label is a function of the feature row
    xs, ys = shuffle_together(x, y, seed=0)
    assert not np.array_equal(xs, x)  # something really moved
    np.testing.assert_array_equal(ys, (xs[:, 0] // 2).astype(np.int64))  # pairing intact
    # Shuffling separately would break the pairing (a classic silent bug)
    bad_y = np.random.default_rng(1).permutation(y)  # independent permutation
    assert not np.array_equal(bad_y, (xs[:, 0] // 2).astype(np.int64))


# AI Example 210: Reproducibility across seeds
@pytest.mark.parametrize("seed", [0, 1, 42, 2024])
def test_210_reproducibility_across_seeds(seed: int) -> None:
    a_train, a_test = train_test_split_idx(50, 0.2, seed)
    b_train, b_test = train_test_split_idx(50, 0.2, seed)
    np.testing.assert_array_equal(a_train, b_train)
    np.testing.assert_array_equal(a_test, b_test)
    # A different seed gives a different split (otherwise seeding would be meaningless)
    c_train, _ = train_test_split_idx(50, 0.2, seed + 1)
    assert not np.array_equal(a_train, c_train)
    # Independent generators don't share state: drawing from one doesn't affect another
    g1 = np.random.default_rng(seed)
    g2 = np.random.default_rng(seed)
    g1.random(10)
    np.testing.assert_array_equal(g2.permutation(5), np.random.default_rng(seed).permutation(5))

"""Evaluation and experiment hygiene: harnesses, gating, configs, seeding, logs, bootstrap, goldens.

AI Examples 491-500.

Run with: pytest m1-foundations/examples_ai/test_ai_50_eval_experiments.py -q
"""

import json
import random
from collections import defaultdict
from collections.abc import Callable
from dataclasses import FrozenInstanceError, dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np
import pytest

Example = tuple[str, str]  # (input text, gold label)

DATASET: list[Example] = [
    ("great movie", "pos"),
    ("loved it", "pos"),
    ("wonderful acting", "pos"),
    ("terrible plot", "neg"),
    ("awful and boring", "neg"),
    ("not good", "neg"),
    ("fine i guess", "neu"),
    ("it was okay", "neu"),
]


def keyword_classifier(text: str) -> str:
    """Toy sentiment model: keyword lookup. Deliberately imperfect."""
    words = set(text.split())
    if words & {"great", "loved", "wonderful", "good"}:
        return "pos"
    if words & {"terrible", "awful", "boring"}:
        return "neg"
    return "neu"


# AI Example 491: Evaluation harness returning accuracy
def evaluate(predict: Callable[[str], str], dataset: list[Example]) -> float:
    if not dataset:
        raise ValueError("empty dataset")
    correct = sum(predict(x) == y for x, y in dataset)
    return correct / len(dataset)


def test_491_evaluation_harness_accuracy() -> None:
    # "not good" contains "good" so the toy model gets it wrong: 7 of 8 correct
    assert evaluate(keyword_classifier, DATASET) == pytest.approx(7 / 8)
    assert evaluate(lambda _: "pos", DATASET) == pytest.approx(3 / 8)  # constant baseline
    with pytest.raises(ValueError):
        evaluate(keyword_classifier, [])


# AI Example 492: Per-class breakdown
def per_class_accuracy(predict: Callable[[str], str], dataset: list[Example]) -> dict[str, float]:
    totals: dict[str, int] = defaultdict(int)
    hits: dict[str, int] = defaultdict(int)
    for x, y in dataset:
        totals[y] += 1
        hits[y] += predict(x) == y
    return {label: hits[label] / totals[label] for label in sorted(totals)}


def test_492_per_class_breakdown() -> None:
    breakdown = per_class_accuracy(keyword_classifier, DATASET)
    assert breakdown == {"neg": pytest.approx(2 / 3), "neu": 1.0, "pos": 1.0}
    # Overall accuracy hides that one class is weak: why per-class numbers matter
    assert min(breakdown, key=lambda k: breakdown[k]) == "neg"


# AI Example 493: Failure case collection
@dataclass(frozen=True)
class Failure:
    text: str
    gold: str
    predicted: str


def collect_failures(predict: Callable[[str], str], dataset: list[Example]) -> list[Failure]:
    return [Failure(x, y, p) for x, y in dataset if (p := predict(x)) != y]


def test_493_failure_case_collection() -> None:
    failures = collect_failures(keyword_classifier, DATASET)
    assert failures == [Failure("not good", "neg", "pos")]  # a negation error to study
    assert collect_failures(lambda x: dict(DATASET)[x], DATASET) == []  # oracle: no failures


# AI Example 494: Threshold gating via assert
def gate(metrics: dict[str, float], thresholds: dict[str, float]) -> None:
    """Fail loudly if any metric is below its minimum (like a CI quality gate)."""
    for name, minimum in thresholds.items():
        assert metrics[name] >= minimum, f"{name}={metrics[name]:.3f} below required {minimum:.3f}"


def test_494_threshold_gating() -> None:
    metrics = {"accuracy": evaluate(keyword_classifier, DATASET)}
    gate(metrics, {"accuracy": 0.85})  # passes: 0.875 >= 0.85
    with pytest.raises(AssertionError, match=r"accuracy=0\.875 below required 0\.900"):
        gate(metrics, {"accuracy": 0.90})


# AI Example 495: Frozen config dataclass with replace() for experiments
@dataclass(frozen=True)
class ExperimentConfig:
    model: str = "baseline"
    lr: float = 1e-3
    epochs: int = 3
    seed: int = 0


def test_495_frozen_config_with_replace() -> None:
    base = ExperimentConfig()
    variant = replace(base, lr=3e-4, seed=1)  # a new object; base is untouched
    assert (base.lr, base.seed) == (1e-3, 0)
    assert (variant.lr, variant.seed, variant.model) == (3e-4, 1, "baseline")
    with pytest.raises(FrozenInstanceError):
        base.lr = 5.0  # type: ignore[misc]
    assert hash(base) == hash(ExperimentConfig())  # frozen -> hashable, usable as a dict key


# AI Example 496: Seeding helper for random and numpy
def seed_everything(seed: int) -> np.random.Generator:
    """Seed the stdlib and legacy numpy global RNGs; return a modern Generator too."""
    random.seed(seed)
    np.random.seed(seed)  # legacy global state, still used by some libraries
    return np.random.default_rng(seed)


def test_496_seeding_helper() -> None:
    rng_a = seed_everything(42)
    a = (random.random(), float(np.random.rand()), float(rng_a.random()))
    rng_b = seed_everything(42)
    b = (random.random(), float(np.random.rand()), float(rng_b.random()))
    assert a == b
    seed_everything(43)
    assert random.random() != a[0]


# AI Example 497: Experiment log as JSON Lines
def append_run(path: Path, record: dict[str, Any]) -> None:
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")  # one JSON object per line


def read_runs(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def test_497_experiment_log_jsonl(tmp_path: Path) -> None:
    log = tmp_path / "runs.jsonl"
    append_run(log, {"run": 1, "lr": 1e-3, "acc": 0.81})
    append_run(log, {"run": 2, "lr": 3e-4, "acc": 0.84})
    runs = read_runs(log)
    assert [r["run"] for r in runs] == [1, 2]
    assert runs[1] == {"acc": 0.84, "lr": 3e-4, "run": 2}
    assert len(log.read_text(encoding="utf-8").splitlines()) == 2
    append_run(log, {"run": 3, "lr": 1e-4, "acc": 0.79})  # appending never rewrites history
    assert len(read_runs(log)) == 3


# AI Example 498: Comparing two runs with paired differences
def paired_differences(a: list[float], b: list[float]) -> dict[str, float]:
    """Per-example score differences (b - a) on the SAME items: more sensitive than comparing means."""
    if len(a) != len(b):
        raise ValueError("runs must be paired item-for-item")
    diff = np.asarray(b) - np.asarray(a)
    return {
        "mean_diff": float(diff.mean()),
        "wins": float((diff > 0).sum()),
        "losses": float((diff < 0).sum()),
        "ties": float((diff == 0).sum()),
    }


def test_498_paired_differences() -> None:
    run_a = [1.0, 0.0, 1.0, 0.0, 1.0, 1.0]
    run_b = [1.0, 1.0, 1.0, 0.0, 0.0, 1.0]
    out = paired_differences(run_a, run_b)
    assert out == {"mean_diff": 0.0, "wins": 1.0, "losses": 1.0, "ties": 4.0}
    better = paired_differences(run_a, [1.0] * 6)
    assert better["mean_diff"] == pytest.approx(2 / 6)
    with pytest.raises(ValueError):
        paired_differences([1.0], [1.0, 0.0])


# AI Example 499: Bootstrap confidence interval with a seeded rng
def bootstrap_ci(
    values: np.ndarray, n_resamples: int, alpha: float, seed: int
) -> tuple[float, float]:
    """Percentile bootstrap CI of the mean: resample with replacement, take quantiles."""
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(values), size=(n_resamples, len(values)))
    means = values[idx].mean(axis=1)
    lo, hi = np.quantile(means, [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi)


def test_499_bootstrap_confidence_interval() -> None:
    scores = np.array([1, 1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1], dtype=float)
    lo, hi = bootstrap_ci(scores, n_resamples=500, alpha=0.05, seed=0)
    assert lo <= scores.mean() <= hi  # 0.75 sits inside its own interval
    assert 0.0 <= lo < hi <= 1.0
    assert (lo, hi) == bootstrap_ci(scores, n_resamples=500, alpha=0.05, seed=0)  # reproducible
    # Constant data has no variance: the interval collapses to a point
    flat_lo, flat_hi = bootstrap_ci(np.ones(10), n_resamples=50, alpha=0.05, seed=0)
    np.testing.assert_allclose([flat_lo, flat_hi], [1.0, 1.0])
    # More data -> narrower interval at the same underlying accuracy
    big_lo, big_hi = bootstrap_ci(np.tile(scores, 10), n_resamples=500, alpha=0.05, seed=0)
    assert (big_hi - big_lo) < (hi - lo)


# AI Example 500: Golden-file regression check
def check_golden(path: Path, actual: dict[str, Any], *, update: bool = False) -> None:
    """Compare output with a stored golden file; create it on first run or when update=True."""
    serialised = json.dumps(actual, sort_keys=True, indent=2) + "\n"
    if update or not path.exists():
        path.write_text(serialised, encoding="utf-8")
        return
    expected = path.read_text(encoding="utf-8")
    assert serialised == expected, "output drifted from golden file"


def test_500_golden_file_regression(tmp_path: Path) -> None:
    golden = tmp_path / "eval_golden.json"
    result = {
        "accuracy": evaluate(keyword_classifier, DATASET),
        "per_class": per_class_accuracy(keyword_classifier, DATASET),
    }
    check_golden(golden, result)  # first run records the golden
    assert golden.exists()
    check_golden(golden, result)  # unchanged behaviour -> passes
    drifted = {**result, "accuracy": 0.5}  # simulate a regression in model behaviour
    with pytest.raises(AssertionError, match="drifted"):
        check_golden(golden, drifted)
    check_golden(golden, drifted, update=True)  # deliberate, reviewed update
    check_golden(golden, drifted)

"""Data cleaning in pure Python on list[dict] records.

Topic: parsing messy numbers, missing values, imputation, deduplication,
outlier detection, type coercion with error collection, text normalisation,
group-by aggregation, pivoting and record validation.

AI Examples 071-080.
"""

import re
import statistics
from collections import defaultdict
from typing import Any

import pytest

type Record = dict[str, Any]


# AI Example 071: Parse numbers from messy strings
_NUM_RE = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$")


def parse_number(text: str) -> float | None:
    s = text.strip().replace(",", "").replace("$", "")
    negative = s.startswith("(") and s.endswith(")")  # accounting style (5)
    if negative:
        s = s[1:-1]
    percent = s.endswith("%")
    if percent:
        s = s[:-1]
    if not _NUM_RE.match(s):
        return None
    value = float(s)
    value = value / 100 if percent else value
    return -value if negative else value


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (" 42 ", 42.0),
        ("$1,234.50", 1234.5),
        ("(5)", -5.0),
        ("12%", 0.12),
        ("1.5e3", 1500.0),
        (".5", 0.5),
        ("abc", None),
        ("1.2.3", None),
        ("", None),
        ("nan", None),  # float('nan') would accept it, a regex does not
    ],
)
def test_071_parse_numbers_from_messy_strings(raw: str, expected: float | None) -> None:
    result = parse_number(raw)
    if expected is None:
        assert result is None
    else:
        assert result == pytest.approx(expected)


# AI Example 072: Detect missing-value markers (None, '', 'NA')
MISSING_TOKENS = frozenset({"", "na", "n/a", "null", "none", "nan", "-"})


def is_missing(value: object) -> bool:
    if value is None:
        return True
    return isinstance(value, str) and value.strip().lower() in MISSING_TOKENS


def missing_counts(rows: list[Record]) -> dict[str, int]:
    columns = {k for row in rows for k in row}
    # A key absent from a row also counts as missing.
    return {c: sum(is_missing(r.get(c)) for r in rows) for c in sorted(columns)}


def test_072_missing_values() -> None:
    assert all(is_missing(v) for v in [None, "", "  ", "NA", "n/a", "Null"])
    assert not any(is_missing(v) for v in [0, 0.0, "0", False, "none of them"])  # 0 is data
    rows: list[Record] = [
        {"age": 30, "city": "NYC"},
        {"age": None, "city": ""},
        {"age": "NA", "city": "LA"},
        {"city": "SF"},
    ]
    assert missing_counts(rows) == {"age": 3, "city": 1}


# AI Example 073: Impute with mean, median or mode
def impute(rows: list[Record], column: str, strategy: str) -> list[Record]:
    present = [r[column] for r in rows if not is_missing(r.get(column))]
    fill: Any = {
        "mean": statistics.fmean,
        "median": statistics.median,
        "mode": statistics.mode,
    }[strategy](present)
    # Return new dicts: never mutate the caller's data.
    return [{**r, column: fill if is_missing(r.get(column)) else r[column]} for r in rows]


def test_073_impute_mean_median_mode() -> None:
    rows: list[Record] = [{"x": 1}, {"x": 2}, {"x": None}, {"x": 9}, {"x": ""}]
    assert [r["x"] for r in impute(rows, "x", "mean")] == [1, 2, 4.0, 9, 4.0]
    assert [r["x"] for r in impute(rows, "x", "median")] == [1, 2, 2, 9, 2]
    cats: list[Record] = [{"c": "a"}, {"c": "b"}, {"c": "a"}, {"c": "NA"}]
    assert [r["c"] for r in impute(cats, "c", "mode")] == ["a", "b", "a", "a"]
    assert rows[2]["x"] is None  # the original is untouched
    # Median is robust to outliers while the mean is not.
    skewed: list[Record] = [{"x": 1}, {"x": 2}, {"x": 3}, {"x": 1000}, {"x": None}]
    assert impute(skewed, "x", "median")[-1]["x"] == 2.5
    assert impute(skewed, "x", "mean")[-1]["x"] == pytest.approx(251.5)


# AI Example 074: Deduplicate while preserving order
def dedupe_records(rows: list[Record], key: str) -> list[Record]:
    seen: set[Any] = set()
    out: list[Record] = []
    for row in rows:
        if row[key] not in seen:
            seen.add(row[key])
            out.append(row)  # first occurrence wins
    return out


def test_074_dedupe_preserving_order() -> None:
    assert list(dict.fromkeys([3, 1, 3, 2, 1])) == [3, 1, 2]  # dicts keep insertion order
    assert len(set([3, 1, 3, 2, 1])) == 3  # a set dedupes too but promises no order
    rows: list[Record] = [
        {"id": 2, "v": "first"},
        {"id": 1, "v": "a"},
        {"id": 2, "v": "second"},
        {"id": 3, "v": "b"},
    ]
    result = dedupe_records(rows, "id")
    assert [r["id"] for r in result] == [2, 1, 3]
    assert result[0]["v"] == "first"
    # Duplicate rows leaking across train/test splits inflate ML metrics.


# AI Example 075: Outlier detection via IQR and z-score
def iqr_outliers(values: list[float], k: float = 1.5) -> list[float]:
    q1, _, q3 = statistics.quantiles(values, n=4, method="inclusive")
    iqr = q3 - q1
    lo, hi = q1 - k * iqr, q3 + k * iqr
    return [v for v in values if v < lo or v > hi]


def zscore_outliers(values: list[float], threshold: float = 2.0) -> list[float]:
    mu, sigma = statistics.fmean(values), statistics.pstdev(values)
    return [v for v in values if sigma > 0 and abs(v - mu) / sigma > threshold]


def test_075_outliers_iqr_and_zscore() -> None:
    data = [10.0, 12.0, 11.0, 13.0, 12.0, 11.0, 100.0]
    assert iqr_outliers(data) == [100.0]
    assert zscore_outliers(data) == [100.0]
    assert iqr_outliers([5.0, 6.0, 7.0, 8.0]) == []
    assert zscore_outliers([4.0, 4.0, 4.0]) == []  # zero variance: no division by zero
    # The z-score is inflated by the outlier itself (masking); with n=7 it can
    # never exceed (n-1)/sqrt(n) ~ 2.27, so a threshold of 3 would miss it.
    assert zscore_outliers(data, threshold=3.0) == []


# AI Example 076: Type coercion with error collection
def coerce_rows(
    rows: list[Record], schema: dict[str, type]
) -> tuple[list[Record], list[str]]:
    clean: list[Record] = []
    errors: list[str] = []
    for i, row in enumerate(rows):
        out: Record = {}
        for col, typ in schema.items():
            try:
                out[col] = typ(row[col])
            except (KeyError, ValueError, TypeError) as exc:
                errors.append(f"row {i}, column {col!r}: {type(exc).__name__}")
        clean.append(out)
    return clean, errors


def test_076_type_coercion_with_error_collection() -> None:
    rows: list[Record] = [
        {"age": "31", "score": "0.5"},
        {"age": "x", "score": "1.5"},
        {"age": "40"},
    ]
    clean, errors = coerce_rows(rows, {"age": int, "score": float})
    assert clean[0] == {"age": 31, "score": 0.5}
    assert clean[1] == {"score": 1.5}  # bad field dropped, others kept
    # Errors are collected rather than aborting on the first bad cell.
    assert errors == [
        "row 1, column 'age': ValueError",
        "row 2, column 'score': KeyError",
    ]
    assert int("7") == 7 and int(7.9) == 7  # int() truncates floats silently
    with pytest.raises(ValueError):
        int("7.9")  # but refuses float-looking strings


# AI Example 077: Normalize casing and whitespace
def normalize_text(s: str) -> str:
    # split() with no args collapses any run of whitespace and trims the ends.
    return " ".join(s.split()).casefold()


def test_077_normalize_casing_and_whitespace() -> None:
    assert normalize_text("  New   YORK\t") == "new york"
    assert normalize_text("New\nYork") == normalize_text("new york")
    assert normalize_text("") == ""
    # Category labels that differ only by formatting collapse to one value.
    raw = ["Cat", "cat ", " CAT", "dog", "Dog"]
    assert sorted({normalize_text(x) for x in raw}) == ["cat", "dog"]
    assert "  a  b ".strip() == "a  b"  # strip alone leaves inner runs


# AI Example 078: Group-by aggregation with a dict
def group_mean(rows: list[Record], key: str, value: str) -> dict[str, float]:
    groups: defaultdict[str, list[float]] = defaultdict(list)
    for row in rows:
        groups[row[key]].append(row[value])
    return {k: statistics.fmean(v) for k, v in groups.items()}


def test_078_group_by_aggregation() -> None:
    rows: list[Record] = [
        {"label": "spam", "len": 10},
        {"label": "ham", "len": 4},
        {"label": "spam", "len": 20},
        {"label": "ham", "len": 6},
        {"label": "spam", "len": 30},
    ]
    result = group_mean(rows, "label", "len")
    assert result == {"spam": 20.0, "ham": 5.0}
    assert list(result) == ["spam", "ham"]  # first-seen order
    # Class counts, to check balance before training:
    counts: dict[str, int] = {}
    for r in rows:
        counts[r["label"]] = counts.get(r["label"], 0) + 1
    assert counts == {"spam": 3, "ham": 2}


# AI Example 079: Pivot column-wise data to row-wise records
def columns_to_rows(cols: dict[str, list[Any]]) -> list[Record]:
    # strict=True raises if the columns have different lengths.
    return [dict(zip(cols, vals, strict=True)) for vals in zip(*cols.values(), strict=True)]


def rows_to_columns(rows: list[Record]) -> dict[str, list[Any]]:
    return {k: [r[k] for r in rows] for k in rows[0]} if rows else {}


def test_079_columns_to_rows_pivot() -> None:
    cols = {"x": [1, 2, 3], "y": ["a", "b", "c"]}
    rows = columns_to_rows(cols)
    assert rows == [{"x": 1, "y": "a"}, {"x": 2, "y": "b"}, {"x": 3, "y": "c"}]
    assert rows_to_columns(rows) == cols  # round trip
    with pytest.raises(ValueError):
        columns_to_rows({"x": [1, 2], "y": ["a"]})
    assert rows_to_columns([]) == {}


# AI Example 080: Validate records and report bad rows
def validate_rows(rows: list[Record]) -> dict[int, list[str]]:
    report: dict[int, list[str]] = {}
    for i, row in enumerate(rows):
        problems: list[str] = []
        age = row.get("age")
        if not isinstance(age, int) or isinstance(age, bool):
            problems.append("age must be int")
        elif not 0 <= age <= 120:
            problems.append("age out of range")
        if not row.get("email") or "@" not in str(row["email"]):
            problems.append("invalid email")
        if problems:
            report[i] = problems
    return report


def test_080_validate_records_and_report() -> None:
    rows: list[Record] = [
        {"age": 30, "email": "a@x.com"},
        {"age": 200, "email": "b@x.com"},
        {"age": "30", "email": "nope"},
        {"email": ""},
        {"age": True, "email": "t@x.com"},  # bool is an int subclass: guard it
    ]
    report = validate_rows(rows)
    assert 0 not in report
    assert report == {
        1: ["age out of range"],
        2: ["age must be int", "invalid email"],
        3: ["age must be int", "invalid email"],
        4: ["age must be int"],
    }
    good = [r for i, r in enumerate(rows) if i not in report]
    assert good == [rows[0]]

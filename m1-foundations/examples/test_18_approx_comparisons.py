"""Topic: comparing floats and decimals with `pytest.approx` and `math.isclose`.

Examples 171-180.
"""

import math
from decimal import Decimal

import pytest


# Example 171: approx with relative and absolute tolerance
def measured_length() -> float:
    return 100.04


def test_171_approx_rel_and_abs() -> None:
    assert measured_length() == pytest.approx(100.0, rel=1e-3)  # within 0.1% (0.1)
    assert measured_length() == pytest.approx(100.0, abs=0.05)  # within +/-0.05
    assert measured_length() != pytest.approx(100.0, abs=0.01)  # too far away
    # Default tolerance is rel=1e-6, so this is "not approximately" 100.0.
    assert measured_length() != pytest.approx(100.0)


# Example 172: approx on lists, tuples and dicts
def coordinates() -> tuple[float, float]:
    return (0.1 + 0.2, 1 / 3)


def test_172_approx_sequences_and_mappings() -> None:
    assert coordinates() == pytest.approx((0.3, 0.3333333333))
    assert [0.1 + 0.2, 0.2 + 0.4] == pytest.approx([0.3, 0.6])
    assert {"x": 0.1 + 0.2, "y": 1.0} == pytest.approx({"x": 0.3, "y": 1.0})
    # Keys must match exactly; only the values are compared approximately.
    assert {"x": 0.3} != pytest.approx({"z": 0.3})


# Example 173: approx with zero needs an absolute tolerance
def tiny_residual() -> float:
    return 1e-13


def test_173_approx_with_zero() -> None:
    # Relative tolerance of 0 is 0, but approx's default abs=1e-12 rescues it.
    assert tiny_residual() == pytest.approx(0)
    # With rel only, a nonzero value can never equal an expected 0.
    assert tiny_residual() != pytest.approx(0, rel=1e-3, abs=0)
    assert 1e-3 != pytest.approx(0)  # too large for the default abs
    assert 1e-3 == pytest.approx(0, abs=1e-2)


# Example 174: nan_ok for NaN comparisons
def divide_or_nan(a: float, b: float) -> float:
    return a / b if b else math.nan


def test_174_approx_nan_ok() -> None:
    result = divide_or_nan(1.0, 0.0)
    assert result != result  # NaN is never equal to itself
    assert result != pytest.approx(math.nan)  # approx also refuses by default
    assert result == pytest.approx(math.nan, nan_ok=True)


# Example 175: approx with Decimal
def total_price(prices: list[Decimal]) -> Decimal:
    return sum(prices, Decimal("0"))


def test_175_approx_decimal() -> None:
    total = total_price([Decimal("19.99"), Decimal("5.01")])
    assert total == Decimal("25.00")  # Decimals are exact, no approx needed
    # approx still helps when a value carries tiny noise, e.g. from a conversion.
    noisy = Decimal("25.0000001")
    assert noisy == pytest.approx(Decimal("25"), rel=Decimal("1e-6"))
    assert noisy != Decimal("25")


# Example 176: math.isclose versus pytest.approx
def ratio() -> float:
    return 0.1 * 3


def test_176_isclose_vs_approx() -> None:
    assert ratio() != 0.3  # 0.30000000000000004
    assert math.isclose(ratio(), 0.3)  # default rel_tol=1e-09
    assert ratio() == pytest.approx(0.3)
    # isclose has abs_tol=0 by default, so comparing against 0 always fails.
    assert not math.isclose(1e-13, 0.0)
    assert 1e-13 == pytest.approx(0.0)  # approx defaults abs=1e-12


# Example 177: The classic 0.1 + 0.2 pitfall
def add(a: float, b: float) -> float:
    return a + b


def test_177_float_pitfall_point_one_plus_point_two() -> None:
    assert add(0.1, 0.2) != 0.3
    assert add(0.1, 0.2) == 0.30000000000000004
    assert add(0.1, 0.2) == pytest.approx(0.3)


# Example 178: Summing many floats
def sum_naive(values: list[float]) -> float:
    total = 0.0
    for v in values:
        total += v
    return total


def test_178_sum_of_floats() -> None:
    values = [0.1] * 10
    assert sum_naive(values) != 1.0  # error accumulates: 0.9999999999999999
    # Note: builtin sum() uses compensated summation since Python 3.12, so it is
    # more accurate than a manual loop, but still not guaranteed exact.
    assert math.fsum(values) == 1.0  # fsum tracks the lost low-order bits
    assert sum_naive(values) == pytest.approx(1.0)


# Example 179: Rounding surprises
def round_money(value: float) -> float:
    return round(value, 2)


def test_179_rounding() -> None:
    # 2.675 is stored as 2.67499999..., so it rounds down, not up.
    assert round_money(2.675) == 2.67
    # Python uses banker's rounding (half to even) for exactly-representable halves.
    assert round(0.5) == 0
    assert round(1.5) == 2
    assert round(2.5) == 2
    assert round_money(1.005) == pytest.approx(1.0, abs=0.01)


# Example 180: Percentages, and approx with ordering
def percent(part: float, whole: float) -> float:
    return part / whole * 100


def test_180_percentages_and_ordering() -> None:
    pct = percent(1, 3)
    assert pct == pytest.approx(33.3333, rel=1e-4)
    # approx only supports == and !=. Ordering against it raises TypeError.
    with pytest.raises(TypeError):
        assert pct < pytest.approx(34.0)  # type: ignore[operator]
    # For ordering, compare against explicit bounds instead.
    assert 33.0 < pct < 34.0
    assert percent(50, 200) == pytest.approx(25.0)

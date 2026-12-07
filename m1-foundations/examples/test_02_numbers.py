"""Numbers: int/float/Decimal/Fraction, divmod, rounding, math, bit ops, float pitfalls.

Examples 011-020.
"""

import math
from decimal import ROUND_HALF_UP, Decimal, getcontext, localcontext
from fractions import Fraction

import pytest


# Example 011: Integers have arbitrary precision
def factorial(n: int) -> int:
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


def test_011_big_ints() -> None:
    assert factorial(25) == 15511210043330985984000000  # no overflow in Python
    assert factorial(20) == math.factorial(20)
    assert 10**30 + 1 - 10**30 == 1
    assert 1_000_000 == 10**6  # underscores are just readability


# Example 012: / vs // vs % with negative numbers
def floor_and_mod(a: int, b: int) -> tuple[int, int]:
    return a // b, a % b


def test_012_floor_division_and_modulo() -> None:
    assert 7 / 2 == 3.5  # true division always gives a float
    assert floor_and_mod(7, 2) == (3, 1)
    # // floors toward negative infinity, and % takes the sign of the divisor.
    assert floor_and_mod(-7, 2) == (-4, 1)
    assert floor_and_mod(7, -2) == (-4, -1)
    assert int(-7 / 2) == -3  # int() truncates toward zero instead
    with pytest.raises(ZeroDivisionError):
        floor_and_mod(1, 0)


# Example 013: divmod gives quotient and remainder together
def to_hms(total_seconds: int) -> tuple[int, int, int]:
    minutes, seconds = divmod(total_seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return hours, minutes, seconds


def test_013_divmod() -> None:
    assert to_hms(3725) == (1, 2, 5)
    assert divmod(-7, 2) == (-4, 1)
    assert divmod(7.5, 2) == (3.0, 1.5)


# Example 014: Rounding: banker's rounding and alternatives
def round_half_up(value: str) -> Decimal:
    return Decimal(value).quantize(Decimal("1"), rounding=ROUND_HALF_UP)


def test_014_rounding() -> None:
    # Built-in round() rounds exact halves to the nearest EVEN number.
    assert round(0.5) == 0
    assert round(1.5) == 2
    assert round(2.5) == 2
    assert round(3.14159, 2) == 3.14
    assert round(1234, -2) == 1200
    assert round_half_up("2.5") == Decimal("3")
    assert math.floor(-2.5) == -3
    assert math.ceil(-2.5) == -2
    assert math.trunc(-2.5) == -2


# Example 015: Float pitfalls and safe comparison
def nearly_equal(a: float, b: float) -> bool:
    return math.isclose(a, b, rel_tol=1e-9)


def test_015_float_pitfalls() -> None:
    assert 0.1 + 0.2 != 0.3  # binary floats cannot store 0.1 exactly
    assert nearly_equal(0.1 + 0.2, 0.3)
    assert 0.1 + 0.2 == pytest.approx(0.3)
    total = 0.0
    for _ in range(10):
        total += 0.1  # naive accumulation drifts
    assert total != 1.0
    assert math.fsum([0.1] * 10) == 1.0  # fsum tracks lost low-order bits
    assert 2**53 + 1.0 == 2**53  # beyond 2**53 floats skip integers


# Example 016: Decimal for exact decimal arithmetic
def add_prices(prices: list[str]) -> Decimal:
    # Always build Decimal from strings; Decimal(0.1) captures the float error.
    return sum((Decimal(p) for p in prices), start=Decimal("0"))


def test_016_decimal() -> None:
    assert add_prices(["0.10", "0.20"]) == Decimal("0.30")
    assert Decimal(0.1) != Decimal("0.1")
    assert Decimal("1.10") + Decimal("2.205") == Decimal("3.305")
    assert str(Decimal("2.50") * 2) == "5.00"  # trailing zeros are preserved
    with localcontext() as ctx:
        ctx.prec = 5
        assert Decimal(1) / Decimal(3) == Decimal("0.33333")
    assert getcontext().prec == 28  # default restored outside the block


# Example 017: Fraction for exact rational numbers
def average_fraction(values: list[Fraction]) -> Fraction:
    return sum(values, start=Fraction(0)) / len(values)


def test_017_fraction() -> None:
    assert Fraction(1, 3) + Fraction(1, 6) == Fraction(1, 2)  # auto-reduced
    assert average_fraction([Fraction(1, 2), Fraction(1, 3)]) == Fraction(5, 12)
    assert Fraction("0.75") == Fraction(3, 4)
    assert Fraction(0.5) == Fraction(1, 2)
    assert Fraction(1, 3).limit_denominator(2) == Fraction(1, 2)
    assert float(Fraction(1, 4)) == 0.25


# Example 018: The math module
def hypotenuse(a: float, b: float) -> float:
    return math.sqrt(a * a + b * b)


def test_018_math_module() -> None:
    assert hypotenuse(3, 4) == 5.0
    assert math.hypot(3, 4) == 5.0
    assert math.gcd(12, 18) == 6
    assert math.lcm(4, 6) == 12
    assert math.isqrt(17) == 4  # exact integer square root
    assert math.pi == pytest.approx(3.14159265, rel=1e-8)
    assert math.log2(1024) == 10.0
    assert math.comb(5, 2) == 10
    assert math.isnan(math.nan) and not math.isfinite(math.inf)
    with pytest.raises(ValueError):
        math.sqrt(-1)


# Example 019: Bitwise operations
def set_flag(flags: int, bit: int) -> int:
    return flags | (1 << bit)


def has_flag(flags: int, bit: int) -> bool:
    return bool(flags & (1 << bit))


def test_019_bit_ops() -> None:
    flags = set_flag(0, 0)
    flags = set_flag(flags, 3)
    assert flags == 0b1001
    assert has_flag(flags, 3) and not has_flag(flags, 1)
    assert flags ^ 0b0001 == 0b1000  # XOR toggles
    assert flags & ~0b1000 == 0b0001  # clear a bit with AND NOT
    assert 1 << 4 == 16 and 16 >> 2 == 4
    assert (0b1011).bit_count() == 3
    assert (255).bit_length() == 8
    assert ~5 == -6  # two's-complement identity: ~x == -x - 1


# Example 020: int/float conversions and special values
def parse_number(text: str) -> int | float:
    try:
        return int(text)
    except ValueError:
        return float(text)


def test_020_conversions_and_special_values() -> None:
    assert parse_number("42") == 42 and isinstance(parse_number("42"), int)
    assert parse_number("4.5") == 4.5
    assert int("ff", 16) == 255
    assert int(3.99) == 3  # truncates
    assert float("inf") > 10**308
    nan = float("nan")
    assert nan != nan  # NaN is not equal to itself
    assert isinstance(True, int) and True + True == 2
    with pytest.raises(ValueError):
        int("3.5")
    with pytest.raises(OverflowError):
        float(10**400)

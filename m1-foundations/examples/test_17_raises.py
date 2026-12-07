"""Topic: asserting on exceptions with `pytest.raises` and `pytest.RaisesGroup`.

Examples 161-170.
"""

from contextlib import AbstractContextManager, nullcontext

import pytest


# Example 161: pytest.raises basic usage
def divide(a: int, b: int) -> float:
    return a / b


def test_161_raises_basic() -> None:
    with pytest.raises(ZeroDivisionError):
        divide(1, 0)


# Example 162: match= checks the message with re.search
def parse_age(text: str) -> int:
    age = int(text)
    if age < 0:
        raise ValueError(f"age must be non-negative, got {age}")
    return age


def test_162_raises_match_message() -> None:
    # match is a regex used with re.search, so escape special characters.
    with pytest.raises(ValueError, match=r"non-negative, got -3"):
        parse_age("-3")
    with pytest.raises(ValueError, match=r"^invalid literal"):  # from int() itself
        parse_age("abc")


# Example 163: excinfo.value, excinfo.type and args
def lookup(key: str) -> int:
    table = {"a": 1}
    return table[key]


def test_163_excinfo_value_type_args() -> None:
    with pytest.raises(KeyError) as excinfo:
        lookup("zzz")
    assert excinfo.type is KeyError
    assert excinfo.value.args == ("zzz",)
    assert "zzz" in str(excinfo.value)
    # excinfo is only populated AFTER the with-block exits, so use it outside.


# Example 164: check= for arbitrary extra validation (pytest 8.4+)
class HttpError(Exception):
    def __init__(self, status: int) -> None:
        super().__init__(f"HTTP {status}")
        self.status = status


def fetch_status(status: int) -> str:
    if status >= 400:
        raise HttpError(status)
    return "ok"


def test_164_raises_check_callable() -> None:
    def is_client_error(exc: HttpError) -> bool:
        return 400 <= exc.status < 500

    with pytest.raises(HttpError, check=is_client_error):
        fetch_status(404)


# Example 165: Subclass matching (and how to demand the exact type)
def open_missing() -> None:
    raise FileNotFoundError("nope.txt")


def test_165_raises_matches_subclasses() -> None:
    # FileNotFoundError is a subclass of OSError, so both match.
    with pytest.raises(OSError):
        open_missing()
    with pytest.raises(FileNotFoundError):
        open_missing()
    # To require the exact class, compare the type explicitly.
    with pytest.raises(OSError) as excinfo:
        open_missing()
    assert excinfo.type is FileNotFoundError


# Example 166: Keep the `with` block to the one raising line
def build_report(rows: list[int]) -> str:
    if not rows:
        raise ValueError("no rows")
    return ",".join(map(str, rows))


def test_166_raises_only_the_raising_line() -> None:
    rows: list[int] = []
    # Setup stays outside the block; otherwise a stray ValueError in setup
    # would be mistaken for the one under test.
    with pytest.raises(ValueError, match="no rows"):
        build_report(rows)
    # Code after the raising line inside the block would never run, so assert
    # on the outcome after the block instead.
    assert rows == []


# Example 167: ExceptionGroup with pytest.RaisesGroup
def validate_all(values: list[int]) -> None:
    errors: list[Exception] = []
    for v in values:
        if v < 0:
            errors.append(ValueError(f"negative: {v}"))
        if v == 0:
            errors.append(ZeroDivisionError("zero"))
    if errors:
        raise ExceptionGroup("validation failed", errors)


def test_167_raises_group() -> None:
    # Matches a group containing exactly these leaf exceptions (any order).
    with pytest.RaisesGroup(ValueError, ZeroDivisionError):
        validate_all([-1, 0])
    # A narrower group: a single leaf, matched by message.
    with pytest.RaisesGroup(pytest.RaisesExc(ValueError, match="negative: -7")):
        validate_all([-7])


# Example 168: pytest.raises combined with parametrize
def to_percent(text: str) -> int:
    value = int(text)
    if not 0 <= value <= 100:
        raise ValueError("out of range")
    return value


@pytest.mark.parametrize(
    ("text", "exc_type"),
    [("abc", ValueError), ("101", ValueError), ("-1", ValueError), ("", ValueError)],
)
def test_168_raises_with_parametrize(text: str, exc_type: type[Exception]) -> None:
    with pytest.raises(exc_type):
        to_percent(text)


# Example 169: Custom exception attributes
class InsufficientFunds(Exception):
    def __init__(self, balance: int, needed: int) -> None:
        super().__init__(f"balance {balance} < needed {needed}")
        self.balance = balance
        self.needed = needed


def withdraw(balance: int, amount: int) -> int:
    if amount > balance:
        raise InsufficientFunds(balance, amount)
    return balance - amount


def test_169_custom_exception_attributes() -> None:
    with pytest.raises(InsufficientFunds) as excinfo:
        withdraw(50, 80)
    assert excinfo.value.balance == 50
    assert excinfo.value.needed == 80
    assert excinfo.value.needed - excinfo.value.balance == 30


# Example 170: No exception expected, via nullcontext in a parametrized test
def safe_ratio(a: int, b: int) -> float:
    if b == 0:
        raise ZeroDivisionError("b is zero")
    return a / b


@pytest.mark.parametrize(
    ("a", "b", "expectation"),
    [
        (6, 3, nullcontext()),  # nullcontext() means "nothing should be raised"
        (1, 0, pytest.raises(ZeroDivisionError)),
    ],
)
def test_170_no_exception_with_nullcontext(
    a: int, b: int, expectation: AbstractContextManager[object]
) -> None:
    with expectation:
        safe_ratio(a, b)

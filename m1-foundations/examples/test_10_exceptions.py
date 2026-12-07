"""Exceptions.

Topic: try/except/else/finally, custom exceptions, chaining with raise from,
re-raising, ExceptionGroup and except*, with-statement cleanup, error
messages, EAFP vs LBYL, assert vs raise, and common KeyError / IndexError /
ValueError cases.

Examples 091-100.
"""

from types import TracebackType

import pytest


# Example 091: try/except/else/finally - which block runs when
def parse_int(text: str, log: list[str]) -> int | None:
    try:
        value = int(text)
    except ValueError:
        log.append("except")
        return None
    else:  # runs only if the try block raised nothing
        log.append("else")
        return value
    finally:  # always runs, even after a return
        log.append("finally")


def test_091_try_except_else_finally() -> None:
    ok_log: list[str] = []
    assert parse_int("42", ok_log) == 42
    assert ok_log == ["else", "finally"]

    bad_log: list[str] = []
    assert parse_int("abc", bad_log) is None
    assert bad_log == ["except", "finally"]


# Example 092: Custom exceptions subclass Exception
class InsufficientFundsError(Exception):
    def __init__(self, balance: float, amount: float) -> None:
        super().__init__(f"cannot withdraw {amount}; balance is {balance}")
        self.balance = balance
        self.amount = amount
        self.shortfall = amount - balance


def withdraw(balance: float, amount: float) -> float:
    if amount > balance:
        raise InsufficientFundsError(balance, amount)
    return balance - amount


def test_092_custom_exception() -> None:
    assert withdraw(100, 30) == 70
    with pytest.raises(InsufficientFundsError) as excinfo:
        withdraw(50, 80)
    assert excinfo.value.shortfall == 30  # custom attributes carry structured data
    assert isinstance(excinfo.value, Exception)  # so it can be caught generically too


# Example 093: Exception chaining with "raise ... from ..."
class ConfigError(Exception):
    pass


def load_port(raw: str) -> int:
    try:
        return int(raw)
    except ValueError as exc:
        raise ConfigError(f"invalid port: {raw!r}") from exc  # explicit cause


def test_093_raise_from_chaining() -> None:
    with pytest.raises(ConfigError) as excinfo:
        load_port("http")
    assert isinstance(excinfo.value.__cause__, ValueError)  # original error is preserved
    assert excinfo.value.__suppress_context__ is True  # "from" marks the chain as explicit

    # "from None" hides the original error from the traceback entirely.
    try:
        try:
            int("x")
        except ValueError:
            raise ConfigError("hidden") from None
    except ConfigError as exc:
        assert exc.__cause__ is None
        assert exc.__suppress_context__ is True


# Example 094: Re-raise with bare "raise" after partial handling
def process(items: list[str], log: list[str]) -> int:
    try:
        return sum(int(item) for item in items)
    except ValueError:
        log.append("logged failure")
        raise  # re-raises the *same* exception with its original traceback


def test_094_reraise() -> None:
    log: list[str] = []
    assert process(["1", "2"], log) == 3
    assert log == []
    with pytest.raises(ValueError, match="invalid literal"):
        process(["1", "x"], log)
    assert log == ["logged failure"]  # we handled a side effect, then let it propagate


# Example 095: ExceptionGroup and except* handle several errors at once
def run_tasks() -> None:
    raise ExceptionGroup(
        "tasks failed",
        [ValueError("bad value"), TypeError("bad type"), ValueError("another bad value")],
    )


def test_095_exception_group_except_star() -> None:
    seen: dict[str, list[str]] = {"value": [], "type": []}
    try:
        run_tasks()
    except* ValueError as group:  # receives a group holding only the ValueErrors
        seen["value"] = [str(exc) for exc in group.exceptions]
    except* TypeError as group:  # each except* clause matches independently
        seen["type"] = [str(exc) for exc in group.exceptions]
    assert seen == {"value": ["bad value", "another bad value"], "type": ["bad type"]}

    # pytest.raises works too; unhandled leftovers stay in a group.
    with pytest.raises(ExceptionGroup) as excinfo:
        run_tasks()
    assert excinfo.group_contains(TypeError, match="bad type")
    assert len(excinfo.value.exceptions) == 3


# Example 096: Context managers guarantee cleanup (with-statement)
class Resource:
    def __init__(self, log: list[str]) -> None:
        self.log = log

    def __enter__(self) -> "Resource":
        self.log.append("open")
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> bool:
        self.log.append("close")
        return False  # False means: do not swallow the exception


def test_096_with_cleanup() -> None:
    log: list[str] = []
    with Resource(log):
        log.append("work")
    assert log == ["open", "work", "close"]

    log.clear()
    with pytest.raises(RuntimeError):
        with Resource(log):
            raise RuntimeError("boom")
    assert log == ["open", "close"]  # cleanup ran even though the body failed


# Example 097: Reading error messages and args
def divide(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("denominator must not be zero")
    return a / b


def test_097_error_messages() -> None:
    with pytest.raises(ZeroDivisionError, match="must not be zero"):  # match uses re.search
        divide(1, 0)
    try:
        divide(1, 0)
    except ZeroDivisionError as exc:
        assert str(exc) == "denominator must not be zero"
        assert exc.args == ("denominator must not be zero",)
        assert repr(exc) == "ZeroDivisionError('denominator must not be zero')"
    # The built-in error text is also stable enough to read and learn from.
    with pytest.raises(ZeroDivisionError, match="division by zero"):
        1 / 0  # noqa: B018


# Example 098: EAFP (try it) vs LBYL (check first)
def get_age_lbyl(data: dict[str, int], name: str) -> int:
    if name in data:  # Look Before You Leap
        return data[name]
    return -1


def get_age_eafp(data: dict[str, int], name: str) -> int:
    try:  # Easier to Ask Forgiveness than Permission
        return data[name]
    except KeyError:
        return -1


def test_098_eafp_vs_lbyl() -> None:
    ages = {"ada": 36}
    assert get_age_lbyl(ages, "ada") == get_age_eafp(ages, "ada") == 36
    assert get_age_lbyl(ages, "bob") == get_age_eafp(ages, "bob") == -1
    # EAFP is usually preferred in Python: one lookup, and no race between check and use.
    assert ages.get("bob", -1) == -1  # for dicts, .get() is the idiomatic shortcut


# Example 099: assert (for programmer errors) vs raise (for bad input)
def average(values: list[float]) -> float:
    assert values, "values must not be empty"  # internal invariant; removed under python -O
    return sum(values) / len(values)


def set_percentage(value: int) -> int:
    if not 0 <= value <= 100:  # input validation must never be stripped, so use raise
        raise ValueError(f"percentage out of range: {value}")
    return value


def test_099_assert_vs_raise() -> None:
    assert average([1, 2, 3]) == pytest.approx(2.0)
    with pytest.raises(AssertionError, match="must not be empty"):
        average([])
    assert set_percentage(50) == 50
    with pytest.raises(ValueError, match="out of range: 101"):
        set_percentage(101)


# Example 100: Typical KeyError, IndexError and ValueError cases
@pytest.mark.parametrize(
    ("action", "expected"),
    [
        (lambda: {"a": 1}["b"], KeyError),  # missing dict key
        (lambda: [1, 2, 3][10], IndexError),  # index past the end
        (lambda: int("not a number"), ValueError),  # right type, unacceptable value
        (lambda: int(None), TypeError),  # type: ignore[arg-type]  # wrong type altogether
    ],
    ids=["key", "index", "value", "type"],
)
def test_100_key_index_value_errors(action: object, expected: type[Exception]) -> None:
    assert callable(action)
    with pytest.raises(expected):
        action()
    # KeyError and IndexError share the LookupError base class.
    assert issubclass(KeyError, LookupError)
    assert issubclass(IndexError, LookupError)
    assert not issubclass(ValueError, LookupError)

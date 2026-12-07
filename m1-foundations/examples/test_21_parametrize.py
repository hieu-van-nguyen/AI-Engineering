"""pytest.mark.parametrize: args, ids, pytest.param, stacking, exceptions, indirect, xfail marks.

Examples 201-210.
"""

from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass

import pytest


# Example 201: Basic parametrize runs one test per value
def is_even(n: int) -> bool:
    return n % 2 == 0


@pytest.mark.parametrize("n", [0, 2, 10, -4])
def test_201_basic_parametrize(n: int) -> None:
    # pytest generates 4 separate tests: test_201_basic_parametrize[0], [2], [10], [-4]
    assert is_even(n)


# Example 202: Multiple arguments use a comma-separated name string
def add(a: int, b: int) -> int:
    return a + b


@pytest.mark.parametrize("a, b, expected", [(1, 2, 3), (0, 0, 0), (-1, 1, 0), (10, -3, 7)])
def test_202_multiple_args(a: int, b: int, expected: int) -> None:
    assert add(a, b) == expected


# Example 203: ids= gives readable test names
def shout(text: str) -> str:
    return text.upper() + "!"


@pytest.mark.parametrize(
    "text, expected",
    [("hi", "HI!"), ("", "!"), ("a b", "A B!")],
    ids=["simple", "empty", "with-space"],  # shows up as test_203_ids[simple], etc.
)
def test_203_ids(text: str, expected: str) -> None:
    assert shout(text) == expected


# Example 204: pytest.param attaches an id to a single case
def clamp(value: int, low: int, high: int) -> int:
    return max(low, min(value, high))


@pytest.mark.parametrize(
    "value, expected",
    [
        pytest.param(-5, 0, id="below-range"),
        pytest.param(5, 5, id="inside-range"),
        pytest.param(99, 10, id="above-range"),
    ],
)
def test_204_pytest_param_id(request: pytest.FixtureRequest, value: int, expected: int) -> None:
    assert clamp(value, 0, 10) == expected
    # The id is part of the node name, so we can see it from inside the test.
    assert request.node.name.startswith("test_204_pytest_param_id[")


# Example 205: Stacked parametrize decorators build a cross product
def describe(color: str, size: int) -> str:
    return f"{color}-{size}"



@pytest.mark.parametrize("size", [1, 2, 3])
@pytest.mark.parametrize("color", ["red", "blue"])
def test_205_stacked_cross_product(color: str, size: int) -> None:
    # 2 colors x 3 sizes = 6 tests. Each one still checks its own pair.
    assert describe(color, size) == f"{color}-{size}"
    assert color in {"red", "blue"}
    assert size in {1, 2, 3}


# Example 206: Expected exceptions with nullcontext / pytest.raises
def safe_divide(a: float, b: float) -> float:
    return a / b


@pytest.mark.parametrize(
    "a, b, expectation",
    [
        (6, 3, nullcontext(2.0)),  # nullcontext = "no exception expected"
        (1, 4, nullcontext(0.25)),
        (1, 0, pytest.raises(ZeroDivisionError)),
    ],
)
def test_206_expected_exceptions(a: float, b: float, expectation: AbstractContextManager[float | None]) -> None:
    # Note: context managers are created at collection time, but each is used only once here.
    with expectation as expected:
        result = safe_divide(a, b)
        if expected is not None:  # nullcontext(enter_result) yields its argument
            assert result == expected


# Example 207: Dataclass instances as structured test cases
@dataclass(frozen=True)
class Case:
    name: str
    text: str
    expected_words: int


def count_words(text: str) -> int:
    return len(text.split())


CASES_207: list[Case] = [
    Case("empty", "", 0),
    Case("single", "hello", 1),
    Case("spaces", "  a   b  c ", 3),
]


@pytest.mark.parametrize("case", CASES_207, ids=lambda c: c.name)  # ids= may be a function
def test_207_dataclass_cases(case: Case) -> None:
    assert count_words(case.text) == case.expected_words


# Example 208: indirect=True routes the value through a fixture
@dataclass
class Connection:
    dsn: str
    open: bool = True


@pytest.fixture
def connection(request: pytest.FixtureRequest) -> Connection:
    # With indirect parametrization, request.param holds the value from the decorator.
    return Connection(dsn=request.param)


@pytest.mark.parametrize("connection", ["sqlite://a", "sqlite://b"], indirect=True)
def test_208_indirect_fixture(connection: Connection) -> None:
    assert isinstance(connection, Connection)
    assert connection.dsn.startswith("sqlite://")
    assert connection.open


# Example 209: Parametrize over dict items
PRICES_209: dict[str, int] = {"apple": 3, "pear": 5, "plum": 8}


def price_with_tax(price: int, rate_percent: int) -> int:
    return price * (100 + rate_percent) // 100


@pytest.mark.parametrize("name, price", PRICES_209.items(), ids=list(PRICES_209))
def test_209_dict_items(name: str, price: int) -> None:
    # .items() yields (key, value) tuples, which unpack into the two argnames.
    assert PRICES_209[name] == price
    assert price_with_tax(price, 0) == price


# Example 210: marks=pytest.mark.xfail on a single case
def triple(n: int) -> int:
    return n * 3


@pytest.mark.parametrize(
    "n, expected",
    [
        (1, 3),
        (2, 6),
        # This case is wrong on purpose (triple(3) is 9). strict=True means an
        # unexpected pass would be reported as a failure, so this must really fail.
        pytest.param(3, 10, marks=pytest.mark.xfail(strict=True, reason="deliberately wrong expectation")),
    ],
)
def test_210_xfail_one_case(n: int, expected: int) -> None:
    assert triple(n) == expected

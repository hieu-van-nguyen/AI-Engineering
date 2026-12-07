"""Subtests, parametrize ids and data-driven test patterns.

Topic: the built-in ``subtests`` fixture (pytest 9), ``pytest.param`` ids,
custom id functions, enum ids, eager generators, inline data tables,
import-time data, default ids for bytes/None/bool and ``indirect`` parameters.

Examples 271-280.
"""

import enum
import io
import itertools

import pytest


# ---------------------------------------------------------------------------
# Example 271: built-in subtests fixture for loop cases
# ---------------------------------------------------------------------------
def is_even(n: int) -> bool:
    return n % 2 == 0


def test_271_subtests_loop(subtests: pytest.Subtests) -> None:
    # Each `with subtests.test(...)` is reported separately; a failure in one
    # iteration would not stop the remaining iterations (unlike a plain loop).
    for i in range(0, 10, 2):
        with subtests.test(msg="even numbers", i=i):
            assert is_even(i)


# ---------------------------------------------------------------------------
# Example 272: pytest.param with explicit ids
# ---------------------------------------------------------------------------
def celsius_to_fahrenheit(c: float) -> float:
    return c * 9 / 5 + 32


@pytest.mark.parametrize(
    ("celsius", "fahrenheit"),
    [
        pytest.param(0, 32, id="freezing"),
        pytest.param(100, 212, id="boiling"),
        pytest.param(-40, -40, id="scales-meet"),
    ],
)
def test_272_pytest_param_ids(
    celsius: float, fahrenheit: float, request: pytest.FixtureRequest
) -> None:
    assert celsius_to_fahrenheit(celsius) == fahrenheit
    assert request.node.callspec.id in {"freezing", "boiling", "scales-meet"}


# ---------------------------------------------------------------------------
# Example 273: custom ids function
# ---------------------------------------------------------------------------
def word_count(text: str) -> int:
    return len(text.split())


def _text_id(value: object) -> str | None:
    # Returning None falls back to pytest's default id for that value.
    if isinstance(value, str):
        return f"{len(value)}chars"
    return None


@pytest.mark.parametrize(("text", "expected"), [("a b", 2), ("hello", 1), ("", 0)], ids=_text_id)
def test_273_custom_ids_function(text: str, expected: int, request: pytest.FixtureRequest) -> None:
    assert word_count(text) == expected
    # The function is called once per value, so ids look like "3chars-2".
    assert request.node.callspec.id == f"{len(text)}chars-{expected}"


# ---------------------------------------------------------------------------
# Example 274: ids taken from enum values
# ---------------------------------------------------------------------------
class Color(enum.Enum):
    RED = "red"
    GREEN = "green"
    BLUE = "blue"


def hex_code(color: Color) -> str:
    return {Color.RED: "#f00", Color.GREEN: "#0f0", Color.BLUE: "#00f"}[color]


@pytest.mark.parametrize("color", list(Color), ids=lambda c: c.value)
def test_274_ids_from_enum_values(color: Color, request: pytest.FixtureRequest) -> None:
    # Without ids=, the id would be the less friendly "Color.RED".
    assert request.node.callspec.id == color.value
    assert hex_code(color).startswith("#")


# ---------------------------------------------------------------------------
# Example 275: generators are evaluated eagerly (materialize them into a list)
# ---------------------------------------------------------------------------
_squares_gen = (n * n for n in range(1, 5))  # one-shot generator
# Passing a generator straight to parametrize is deprecated in pytest 9.1 (it
# raises), because a one-shot iterator cannot be re-read. Materialize it once at
# import time instead; the generator is then fully consumed before any test runs.
_SQUARES = list(_squares_gen)


@pytest.mark.parametrize("square", _SQUARES)
def test_275_generator_evaluated_eagerly(square: int) -> None:
    assert next(_squares_gen, None) is None  # already exhausted at collection
    assert square in {1, 4, 9, 16}
    assert len(_SQUARES) == 4


# ---------------------------------------------------------------------------
# Example 276: file-less data table (inline text parsed with io.StringIO)
# ---------------------------------------------------------------------------
_TABLE = """\
# a  b  expected
1    2  3
10   -4 6
0    0  0
"""


def _parse_table(text: str) -> list[tuple[int, int, int]]:
    rows: list[tuple[int, int, int]] = []
    for line in io.StringIO(text):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        a, b, expected = (int(part) for part in line.split())
        rows.append((a, b, expected))
    return rows


@pytest.mark.parametrize(("a", "b", "expected"), _parse_table(_TABLE))
def test_276_inline_data_table(a: int, b: int, expected: int) -> None:
    assert a + b == expected


# ---------------------------------------------------------------------------
# Example 277: dynamic data built at import time, with generated ids
# ---------------------------------------------------------------------------
_GRID = [
    pytest.param(x, y, x * y, id=f"{x}x{y}") for x, y in itertools.product(range(1, 4), range(1, 4))
]  # built once when the module is imported (no pytest_generate_tests hook needed)


@pytest.mark.parametrize(("x", "y", "product"), _GRID)
def test_277_import_time_dynamic_data(
    x: int, y: int, product: int, request: pytest.FixtureRequest
) -> None:
    assert x * y == product
    assert request.node.callspec.id == f"{x}x{y}"
    assert len(_GRID) == 9


# ---------------------------------------------------------------------------
# Example 278: default ids for bytes, None and booleans
# ---------------------------------------------------------------------------
def describe(value: object) -> str:
    return type(value).__name__


@pytest.mark.parametrize("value", [b"abc", None, True, False])
def test_278_default_ids_bytes_none_bool(value: object, request: pytest.FixtureRequest) -> None:
    expected_ids = {b"abc": "abc", None: "None", True: "True", False: "False"}
    # bytes are ascii-escaped, None/bool use str(); all are readable without ids=.
    assert request.node.callspec.id == expected_ids[value]  # type: ignore[index]
    assert describe(value) in {"bytes", "NoneType", "bool"}


# ---------------------------------------------------------------------------
# Example 279: parametrize with an indirect list
# ---------------------------------------------------------------------------
@pytest.fixture
def username(request: pytest.FixtureRequest) -> str:
    # With indirect, the parametrize value arrives here as request.param.
    return str(request.param).strip().lower()


@pytest.mark.parametrize(
    ("username", "expected_length"),
    [("  Ada ", 3), ("GRACE", 5)],
    indirect=["username"],  # only `username` is routed through the fixture
)
def test_279_indirect_list(username: str, expected_length: int) -> None:
    assert len(username) == expected_length
    assert username == username.lower()


# ---------------------------------------------------------------------------
# Example 280: subtests with several checks per case, none failing
# ---------------------------------------------------------------------------
def normalize_slug(text: str) -> str:
    return "-".join(text.lower().split())


def test_280_subtests_multiple_checks(subtests: pytest.Subtests) -> None:
    cases = {"Hello World": "hello-world", "  Many   Spaces ": "many-spaces", "ONE": "one"}
    for raw, expected in cases.items():
        with subtests.test(msg="result", raw=raw):
            assert normalize_slug(raw) == expected
        with subtests.test(msg="idempotent", raw=raw):
            assert normalize_slug(expected) == expected
        with subtests.test(msg="no spaces", raw=raw):
            assert " " not in normalize_slug(raw)

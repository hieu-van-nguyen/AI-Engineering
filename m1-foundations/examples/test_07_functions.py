"""Functions.

Topic: default arguments, *args/**kwargs, keyword-only and positional-only
parameters, closures, nonlocal, lambda, the mutable-default gotcha, recursion,
and functions as first-class objects.

Examples 061-070.
"""

from collections.abc import Callable

import pytest


# Example 061: Default argument values
def greet(name: str, greeting: str = "Hello") -> str:
    return f"{greeting}, {name}!"


def test_061_default_arguments() -> None:
    assert greet("Ada") == "Hello, Ada!"
    assert greet("Ada", "Hi") == "Hi, Ada!"
    assert greet("Ada", greeting="Hey") == "Hey, Ada!"


# Example 062: *args collects extra positionals, **kwargs collects extra keywords
def describe(*args: int, **kwargs: str) -> tuple[tuple[int, ...], dict[str, str]]:
    return args, kwargs  # args is a tuple, kwargs is a dict


def add_all(*numbers: int) -> int:
    return sum(numbers)


def test_062_args_and_kwargs() -> None:
    assert describe(1, 2, a="x", b="y") == ((1, 2), {"a": "x", "b": "y"})
    assert describe() == ((), {})
    assert add_all(1, 2, 3) == 6
    values = [4, 5, 6]
    assert add_all(*values) == 15  # * unpacks a sequence at the call site
    opts = {"greeting": "Yo"}
    assert greet("Bo", **opts) == "Yo, Bo!"  # ** unpacks a dict at the call site


# Example 063: Keyword-only parameters (after * or *args)
def connect(host: str, *, port: int = 80, secure: bool = False) -> str:
    scheme = "https" if secure else "http"
    return f"{scheme}://{host}:{port}"


def test_063_keyword_only() -> None:
    assert connect("example.com") == "http://example.com:80"
    assert connect("example.com", port=443, secure=True) == "https://example.com:443"
    with pytest.raises(TypeError):
        connect("example.com", 443)  # type: ignore[misc]  # port must be named


# Example 064: Positional-only parameters (before /)
def power(base: int, exponent: int, /) -> int:
    return base**exponent


def test_064_positional_only() -> None:
    assert power(2, 10) == 1024
    with pytest.raises(TypeError):
        power(base=2, exponent=10)  # type: ignore[call-arg]  # names are not accepted


# Example 065: Closures remember variables from the enclosing scope
def make_multiplier(factor: int) -> Callable[[int], int]:
    def multiply(value: int) -> int:
        return value * factor  # "factor" is captured from make_multiplier

    return multiply


def test_065_closures() -> None:
    double = make_multiplier(2)
    triple = make_multiplier(3)
    assert double(5) == 10
    assert triple(5) == 15  # each closure keeps its own captured value


# Example 066: nonlocal lets an inner function rebind an outer variable
def make_counter() -> Callable[[], int]:
    count = 0

    def increment() -> int:
        nonlocal count  # without this line, "count += 1" raises UnboundLocalError
        count += 1
        return count

    return increment


def test_066_nonlocal() -> None:
    counter = make_counter()
    assert [counter(), counter(), counter()] == [1, 2, 3]
    other = make_counter()
    assert other() == 1  # separate state per closure


# Example 067: Lambda is a small anonymous function expression
def sort_by_length(words: list[str]) -> list[str]:
    return sorted(words, key=lambda word: len(word))


def test_067_lambda() -> None:
    assert sort_by_length(["ccc", "a", "bb"]) == ["a", "bb", "ccc"]
    add: Callable[[int, int], int] = lambda a, b: a + b  # noqa: E731
    assert add(2, 3) == 5
    pairs = [(1, "b"), (2, "a")]
    assert sorted(pairs, key=lambda pair: pair[1]) == [(2, "a"), (1, "b")]


# Example 068: The mutable-default-argument gotcha
def append_bad(item: int, bucket: list[int] = []) -> list[int]:  # noqa: B006
    bucket.append(item)  # the default list is created once and shared across calls
    return bucket


def append_good(item: int, bucket: list[int] | None = None) -> list[int]:
    if bucket is None:  # use None as a sentinel and create a fresh list per call
        bucket = []
    bucket.append(item)
    return bucket


def test_068_mutable_default_gotcha() -> None:
    append_bad.__defaults__[0].clear()  # type: ignore[index]  # reset shared state for test isolation
    assert append_bad(1) == [1]
    assert append_bad(2) == [1, 2]  # surprise: the earlier call leaked in
    append_bad.__defaults__[0].clear()  # type: ignore[index]

    assert append_good(1) == [1]
    assert append_good(2) == [2]  # fresh list each time


# Example 069: Recursion (base case plus recursive case)
def factorial(n: int) -> int:
    if n < 0:
        raise ValueError("n must be non-negative")
    if n <= 1:  # base case stops the recursion
        return 1
    return n * factorial(n - 1)


def fibonacci(n: int) -> int:
    return n if n < 2 else fibonacci(n - 1) + fibonacci(n - 2)


def test_069_recursion() -> None:
    assert factorial(0) == 1
    assert factorial(5) == 120
    assert [fibonacci(i) for i in range(8)] == [0, 1, 1, 2, 3, 5, 8, 13]
    with pytest.raises(ValueError, match="non-negative"):
        factorial(-1)


# Example 070: Functions are first-class objects
def apply_twice(func: Callable[[int], int], value: int) -> int:
    return func(func(value))


def increment(value: int) -> int:
    return value + 1


def test_070_first_class_functions() -> None:
    assert apply_twice(increment, 0) == 2  # pass a function as an argument
    ops: dict[str, Callable[[int, int], int]] = {  # store functions in a dict
        "add": lambda a, b: a + b,
        "mul": lambda a, b: a * b,
    }
    assert ops["add"](3, 4) == 7
    assert ops["mul"](3, 4) == 12
    alias = increment  # bind another name to the same function object
    assert alias is increment
    assert alias.__name__ == "increment"

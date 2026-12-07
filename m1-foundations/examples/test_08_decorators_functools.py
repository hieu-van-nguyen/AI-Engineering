"""Decorators and functools.

Topic: simple decorators, decorators with arguments, functools.wraps,
lru_cache, partial, reduce, singledispatch, cached_property, total_ordering,
and a call-counting decorator.

Examples 071-080.
"""

import functools
import operator
from collections.abc import Callable
from functools import cached_property, lru_cache, partial, reduce, singledispatch, total_ordering


# Example 071: A simple decorator wraps a function with extra behaviour
def shout[**P](func: Callable[P, str]) -> Callable[P, str]:
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> str:
        return func(*args, **kwargs).upper() + "!"

    return wrapper


@shout
def hello(name: str) -> str:
    return f"hello {name}"


def test_071_simple_decorator() -> None:
    assert hello("ada") == "HELLO ADA!"
    # "@shout" above is just sugar for: hello = shout(hello)
    assert shout(lambda: "hi")() == "HI!"


# Example 072: A decorator with arguments is a decorator factory (three levels)
def repeat[**P, R](times: int) -> Callable[[Callable[P, R]], Callable[P, list[R]]]:
    def decorator(func: Callable[P, R]) -> Callable[P, list[R]]:
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> list[R]:
            return [func(*args, **kwargs) for _ in range(times)]

        return wrapper

    return decorator


@repeat(times=3)
def ping(message: str) -> str:
    return message


def test_072_decorator_with_arguments() -> None:
    assert ping("x") == ["x", "x", "x"]  # repeat(times=3) returned the real decorator


# Example 073: functools.wraps preserves the wrapped function's metadata
def plain_decorator[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        return func(*args, **kwargs)

    return wrapper


def good_decorator[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        return func(*args, **kwargs)

    return wrapper


@plain_decorator
def undocumented() -> int:
    """Original docstring A."""
    return 1


@good_decorator
def documented() -> int:
    """Original docstring B."""
    return 2


def test_073_functools_wraps() -> None:
    assert undocumented.__name__ == "wrapper"  # metadata lost
    assert undocumented.__doc__ is None
    assert documented.__name__ == "documented"  # metadata preserved
    assert documented.__doc__ == "Original docstring B."
    assert documented.__wrapped__() == 2  # type: ignore[attr-defined]  # wraps exposes the original


# Example 074: lru_cache memoizes results by arguments
_fib_calls: list[int] = []


@lru_cache(maxsize=None)
def cached_fib(n: int) -> int:
    _fib_calls.append(n)  # records every real (non-cached) computation
    return n if n < 2 else cached_fib(n - 1) + cached_fib(n - 2)


def test_074_lru_cache() -> None:
    cached_fib.cache_clear()
    _fib_calls.clear()
    assert cached_fib(10) == 55
    assert len(_fib_calls) == 11  # each n from 0..10 computed exactly once
    info = cached_fib.cache_info()
    assert info.misses == 11
    assert info.hits > 0
    _fib_calls.clear()
    assert cached_fib(10) == 55  # served from cache, body not executed
    assert _fib_calls == []
    cached_fib.cache_clear()


# Example 075: partial pre-fills some arguments of a function
def power(base: int, exponent: int) -> int:
    return base**exponent


def test_075_partial() -> None:
    square = partial(power, exponent=2)
    cube = partial(power, exponent=3)
    assert square(4) == 16
    assert cube(2) == 8
    two_to = partial(power, 2)  # positional pre-fill binds the first argument
    assert two_to(5) == 32
    assert square.func is power
    assert square.keywords == {"exponent": 2}


# Example 076: reduce folds an iterable into a single value
def product(numbers: list[int]) -> int:
    return reduce(operator.mul, numbers, 1)  # 1 is the initial value (also for empty lists)


def test_076_reduce() -> None:
    assert product([1, 2, 3, 4]) == 24
    assert product([]) == 1
    # The accumulator is passed first; this shows the left-to-right fold order.
    assert reduce(lambda acc, ch: acc + ch, "abc", ">") == ">abc"
    assert reduce(lambda a, b: a - b, [10, 3, 2]) == 5  # (10 - 3) - 2


# Example 077: singledispatch picks an implementation by the first argument's type
@singledispatch
def describe(value: object) -> str:
    return f"object: {value!r}"


@describe.register(int)
def _(value: int) -> str:
    return f"int: {value}"


@describe.register(list)
def _(value: list[object]) -> str:
    return f"list of {len(value)}"


def test_077_singledispatch() -> None:
    assert describe(5) == "int: 5"
    assert describe([1, 2]) == "list of 2"
    assert describe("hi") == "object: 'hi'"  # falls back to the base implementation
    assert describe(True) == "int: True"  # bool is a subclass of int


# Example 078: cached_property computes once, then stores the result on the instance
class Dataset:
    def __init__(self, values: list[int]) -> None:
        self.values = values
        self.compute_count = 0

    @cached_property
    def total(self) -> int:
        self.compute_count += 1
        return sum(self.values)


def test_078_cached_property() -> None:
    data = Dataset([1, 2, 3])
    assert data.compute_count == 0  # nothing computed until first access
    assert data.total == 6
    assert data.total == 6
    assert data.compute_count == 1  # second access reused the stored value
    data.values.append(4)
    assert data.total == 6  # stale on purpose: the cache is not invalidated
    del data.total  # deleting the attribute clears the cache
    assert data.total == 10
    assert data.compute_count == 2


# Example 079: total_ordering fills in missing comparison methods
@total_ordering
class Version:
    def __init__(self, major: int, minor: int) -> None:
        self.major = major
        self.minor = minor

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Version):
            return NotImplemented
        return (self.major, self.minor) == (other.major, other.minor)

    def __lt__(self, other: object) -> bool:  # only __eq__ and __lt__ are written by hand
        if not isinstance(other, Version):
            return NotImplemented
        return (self.major, self.minor) < (other.major, other.minor)

    __hash__ = None  # type: ignore[assignment]  # defining __eq__ already disables hashing


def test_079_total_ordering() -> None:
    assert Version(1, 2) < Version(1, 3)
    assert Version(2, 0) > Version(1, 9)  # __gt__ generated by total_ordering
    assert Version(1, 2) <= Version(1, 2)  # __le__ generated
    assert Version(1, 2) >= Version(1, 2)  # __ge__ generated
    assert sorted([Version(2, 0), Version(1, 0)])[0] == Version(1, 0)


# Example 080: A call-counting decorator stores state on the wrapper
def count_calls[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        wrapper.calls += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.calls = 0  # type: ignore[attr-defined]  # functions can carry attributes
    return wrapper


@count_calls
def add(a: int, b: int) -> int:
    return a + b


def test_080_call_counting_decorator() -> None:
    add.calls = 0  # type: ignore[attr-defined]  # reset for isolation
    assert add(1, 2) == 3
    assert add(3, 4) == 7
    assert add.calls == 2  # type: ignore[attr-defined]

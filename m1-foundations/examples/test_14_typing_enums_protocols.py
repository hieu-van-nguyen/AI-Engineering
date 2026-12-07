"""Topic: type hints, TypedDict, Protocol, Enums, Literal, generics and NewType.

Examples 131-140. Hints are not enforced at runtime, but they can be inspected.
"""

from collections.abc import Callable
from enum import Enum, IntEnum, StrEnum, auto
from typing import (
    Literal,
    NewType,
    Optional,
    Protocol,
    TypedDict,
    TypeVar,
    get_args,
    get_type_hints,
    runtime_checkable,
)

import pytest


def greet(name: str, times: int = 1) -> str:
    return ", ".join([f"hi {name}"] * times)


# Example 131: type hints are stored in __annotations__ and are not enforced at runtime
def test_131_basic_type_hints() -> None:
    assert greet.__annotations__ == {"name": str, "times": int, "return": str}
    assert greet("Ada", 2) == "hi Ada, hi Ada"
    # Python does not check the hint: a wrong type still runs (a type checker would object).
    assert greet(5, 1) == "hi 5"  # type: ignore[arg-type]


def shout(name: str | None) -> str:
    if name is None:  # narrowing: after this, type checkers know name is str
        return "HELLO, STRANGER"
    return f"HELLO, {name.upper()}"


# Example 132: `X | None` replaces Optional[X]; check for None before using the value
def test_132_optional_union() -> None:
    assert shout(None) == "HELLO, STRANGER"
    assert shout("ada") == "HELLO, ADA"
    assert (int | None) == Optional[int]  # the two spellings are equivalent
    assert get_args(int | None) == (int, type(None))
    assert isinstance(3, int | str)  # unions also work in isinstance (3.10+)


class Movie(TypedDict):
    title: str
    year: int


class MovieWithRating(Movie, total=False):
    rating: float  # optional key


def describe_movie(movie: Movie) -> str:
    return f"{movie['title']} ({movie['year']})"


# Example 133: TypedDict gives dict shapes for type checkers; at runtime it is a plain dict
def test_133_typed_dict() -> None:
    movie: Movie = {"title": "Alien", "year": 1979}
    assert describe_movie(movie) == "Alien (1979)"
    assert type(movie) is dict  # no runtime class, no validation
    assert get_type_hints(Movie) == {"title": str, "year": int}
    assert MovieWithRating.__required_keys__ == frozenset({"title", "year"})
    assert MovieWithRating.__optional_keys__ == frozenset({"rating"})


@runtime_checkable
class Quacks(Protocol):
    def quack(self) -> str: ...


class Duck:
    def quack(self) -> str:
        return "quack"


class Robot:  # does not inherit from Quacks, but has the right method
    def quack(self) -> str:
        return "beep-quack"


class Rock:
    pass


def make_noise(thing: Quacks) -> str:
    return thing.quack()


# Example 134: Protocol = structural typing; matching methods are enough, no inheritance
def test_134_protocol() -> None:
    assert make_noise(Duck()) == "quack"
    assert make_noise(Robot()) == "beep-quack"
    # runtime_checkable allows isinstance, which only checks that the method exists.
    assert isinstance(Robot(), Quacks)
    assert not isinstance(Rock(), Quacks)


class Color(Enum):
    RED = auto()  # auto() assigns 1, 2, 3, ...
    GREEN = auto()
    BLUE = auto()


# Example 135: Enum members are unique singletons with a name and a value; auto() numbers them
def test_135_enum_and_auto() -> None:
    assert Color.RED.value == 1
    assert Color.BLUE.name == "BLUE"
    assert Color(2) is Color.GREEN  # lookup by value
    assert Color["BLUE"] is Color.BLUE  # lookup by name
    assert [c.name for c in Color] == ["RED", "GREEN", "BLUE"]
    assert Color.RED != 1  # plain Enum members do not equal their values
    with pytest.raises(ValueError):
        Color(99)


class Priority(IntEnum):
    LOW = 1
    HIGH = 3


class Status(StrEnum):
    ACTIVE = auto()  # for StrEnum, auto() is the lowercase member name
    DISABLED = "off"


# Example 136: IntEnum behaves like int and StrEnum like str, so both compare with raw values
def test_136_int_enum_and_str_enum() -> None:
    assert Priority.HIGH > Priority.LOW
    assert Priority.HIGH == 3
    assert sorted([Priority.HIGH, Priority.LOW]) == [Priority.LOW, Priority.HIGH]
    assert Priority.LOW + 1 == 2  # arithmetic gives a plain int

    assert Status.ACTIVE == "active"
    assert Status.DISABLED.upper() == "OFF"  # str methods work
    assert f"state={Status.ACTIVE}" == "state=active"


Mode = Literal["read", "write"]


def open_mode(mode: Mode) -> str:
    if mode not in get_args(Mode):  # types are erased, so validate at runtime if needed
        raise ValueError(f"bad mode: {mode}")
    return "r" if mode == "read" else "w"


# Example 137: Literal restricts a value to specific constants; get_args lists them
def test_137_literal() -> None:
    assert get_args(Mode) == ("read", "write")
    assert open_mode("read") == "r"
    assert open_mode("write") == "w"
    with pytest.raises(ValueError):
        open_mode("append")  # type: ignore[arg-type]


T = TypeVar("T")


def first_old(items: list[T]) -> T:
    return items[0]


def first_new[U](items: list[U]) -> U:  # PEP 695 syntax (3.12+): no TypeVar needed
    return items[0]


class Box[V]:
    def __init__(self, content: V) -> None:
        self.content = content

    def map[R](self, func: Callable[[V], R]) -> "Box[R]":
        return Box(func(self.content))


type Pair[X] = tuple[X, X]  # PEP 695 type alias


def swap[X](pair: Pair[X]) -> Pair[X]:
    return pair[1], pair[0]


# Example 138: generics via TypeVar and via PEP 695 syntax keep the element type linked
def test_138_generics() -> None:
    assert first_old([1, 2, 3]) == 1
    assert first_new(["a", "b"]) == "a"
    box = Box(21).map(lambda n: n * 2).map(str)
    assert box.content == "42"
    assert swap((1, 2)) == (2, 1)
    # Generic parameters live on the function/class object itself.
    assert [p.__name__ for p in Box.__type_params__] == ["V"]
    assert [p.__name__ for p in first_new.__type_params__] == ["U"]


UserId = NewType("UserId", int)


def apply_twice(func: Callable[[int], int], value: int) -> int:
    return func(func(value))


def make_adder(n: int) -> Callable[[int], int]:
    return lambda x: x + n


# Example 139: NewType makes a distinct type for checkers (a no-op at runtime); Callable types functions
def test_139_newtype_and_callable() -> None:
    uid = UserId(42)
    assert uid == 42
    assert type(uid) is int  # NewType returns the original value unchanged

    assert apply_twice(make_adder(5), 1) == 11
    assert apply_twice(lambda x: x * x, 3) == 81


class Config:
    host: str
    port: int
    tags: list[str]
    timeout: float | None


def check_types(obj: dict[str, object], cls: type) -> list[str]:
    """Return names of fields whose value does not match the class's simple hints."""
    problems: list[str] = []
    for name, hint in get_type_hints(cls).items():
        origin = getattr(hint, "__origin__", hint)  # list[str] -> list
        if hint == float | None:
            ok = obj.get(name) is None or isinstance(obj.get(name), float)
        else:
            ok = isinstance(obj.get(name), origin)
        if not ok:
            problems.append(name)
    return problems


# Example 140: typing.get_type_hints exposes hints at runtime, enabling simple validation
def test_140_get_type_hints_runtime_check() -> None:
    assert get_type_hints(Config) == {
        "host": str,
        "port": int,
        "tags": list[str],
        "timeout": float | None,
    }
    good: dict[str, object] = {"host": "h", "port": 80, "tags": ["a"], "timeout": None}
    bad: dict[str, object] = {"host": "h", "port": "80", "tags": ("a",), "timeout": 1.5}
    assert check_types(good, Config) == []
    assert check_types(bad, Config) == ["port", "tags"]
    # Function hints work too, including the return annotation.
    assert get_type_hints(greet) == {"name": str, "times": int, "return": str}

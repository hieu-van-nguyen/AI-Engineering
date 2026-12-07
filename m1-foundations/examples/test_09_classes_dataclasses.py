"""Classes and dataclasses.

Topic: class vs instance attributes, __repr__/__eq__, properties,
classmethod/staticmethod, inheritance and super(), @dataclass, frozen
dataclasses, field(default_factory), __slots__, and abstract base classes.

Examples 081-090.
"""

import dataclasses
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Self

import pytest


# Example 081: Class attributes are shared, instance attributes are per object
class Counter:
    instances: int = 0  # class attribute, shared by every instance

    def __init__(self, label: str) -> None:
        self.label = label  # instance attribute, belongs to this object only
        Counter.instances += 1


def test_081_class_vs_instance_attributes() -> None:
    start = Counter.instances
    a = Counter("a")
    b = Counter("b")
    assert Counter.instances == start + 2
    assert a.instances == b.instances == Counter.instances  # reads fall back to the class
    assert a.label != b.label
    a.instances = 99  # assignment creates an *instance* attribute that shadows the class one
    assert a.instances == 99
    assert b.instances == Counter.instances
    assert "instances" in vars(a) and "instances" not in vars(b)


# Example 082: __repr__ and __eq__ define printing and equality
class Point:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def __repr__(self) -> str:
        return f"Point(x={self.x}, y={self.y})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return NotImplemented
        return (self.x, self.y) == (other.x, other.y)

    __hash__ = None  # type: ignore[assignment]  # mutable and value-equal, so unhashable


def test_082_repr_and_eq() -> None:
    assert repr(Point(1, 2)) == "Point(x=1, y=2)"
    assert Point(1, 2) == Point(1, 2)  # value equality, not identity
    assert Point(1, 2) is not Point(1, 2)
    assert Point(1, 2) != Point(2, 1)
    assert Point(1, 2) != (1, 2)  # NotImplemented on both sides falls back to "not equal"


# Example 083: Properties give validated, attribute-style access
class Temperature:
    def __init__(self, celsius: float) -> None:
        self.celsius = celsius  # goes through the setter, so validation runs here too

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError("below absolute zero")
        self._celsius = value

    @property
    def fahrenheit(self) -> float:  # read-only computed property
        return self._celsius * 9 / 5 + 32


def test_083_properties() -> None:
    temp = Temperature(100)
    assert temp.fahrenheit == pytest.approx(212.0)
    temp.celsius = 0
    assert temp.fahrenheit == pytest.approx(32.0)
    with pytest.raises(ValueError, match="absolute zero"):
        temp.celsius = -300
    with pytest.raises(AttributeError):
        temp.fahrenheit = 50  # type: ignore[misc]  # no setter defined


# Example 084: classmethod receives the class, staticmethod receives nothing
class Date:
    def __init__(self, year: int, month: int, day: int) -> None:
        self.year, self.month, self.day = year, month, day

    @classmethod
    def from_string(cls, text: str) -> Self:  # alternative constructor
        year, month, day = (int(part) for part in text.split("-"))
        return cls(year, month, day)

    @staticmethod
    def is_leap_year(year: int) -> bool:  # utility: needs neither self nor cls
        return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


class SpecialDate(Date):
    pass


def test_084_classmethod_and_staticmethod() -> None:
    date = Date.from_string("2024-02-29")
    assert (date.year, date.month, date.day) == (2024, 2, 29)
    assert isinstance(SpecialDate.from_string("2000-01-01"), SpecialDate)  # cls follows the subclass
    assert Date.is_leap_year(2024)
    assert not Date.is_leap_year(1900)
    assert Date.is_leap_year(2000)


# Example 085: Inheritance and super()
class Animal:
    def __init__(self, name: str) -> None:
        self.name = name

    def speak(self) -> str:
        return f"{self.name} makes a sound"


class Dog(Animal):
    def __init__(self, name: str, tricks: list[str]) -> None:
        super().__init__(name)  # run the parent initializer
        self.tricks = tricks

    def speak(self) -> str:
        return super().speak() + " (woof)"  # extend rather than replace


def test_085_inheritance_and_super() -> None:
    dog = Dog("Rex", ["sit"])
    assert dog.name == "Rex"
    assert dog.tricks == ["sit"]
    assert dog.speak() == "Rex makes a sound (woof)"
    assert isinstance(dog, Animal)
    assert issubclass(Dog, Animal)
    assert Dog.__mro__ == (Dog, Animal, object)  # method resolution order


# Example 086: @dataclass generates __init__, __repr__ and __eq__
@dataclass
class Book:
    title: str
    pages: int = 100  # fields with defaults must come after those without


def test_086_dataclass() -> None:
    book = Book("Python")
    assert book.pages == 100
    assert repr(book) == "Book(title='Python', pages=100)"
    assert book == Book("Python", 100)
    assert book != Book("Python", 200)
    book.pages = 150  # regular dataclasses stay mutable
    assert book.pages == 150


# Example 087: frozen dataclasses are immutable and hashable
@dataclass(frozen=True)
class Coordinate:
    lat: float
    lon: float


def test_087_frozen_dataclass() -> None:
    coord = Coordinate(1.0, 2.0)
    with pytest.raises(dataclasses.FrozenInstanceError):
        coord.lat = 5.0  # type: ignore[misc]
    assert {coord: "home"}[Coordinate(1.0, 2.0)] == "home"  # usable as a dict key
    moved = dataclasses.replace(coord, lat=9.0)  # "modify" by making a copy
    assert moved == Coordinate(9.0, 2.0)
    assert coord.lat == 1.0


# Example 088: field(default_factory=...) avoids shared mutable defaults
@dataclass
class Playlist:
    name: str
    songs: list[str] = field(default_factory=list)  # a fresh list per instance


def test_088_field_default_factory() -> None:
    first = Playlist("rock")
    second = Playlist("jazz")
    first.songs.append("song A")
    assert first.songs == ["song A"]
    assert second.songs == []  # not shared
    # A bare "songs: list[str] = []" is rejected by dataclasses at class creation time.
    with pytest.raises(ValueError, match="mutable default"):

        @dataclass
        class Broken:
            items: list[int] = []  # noqa: RUF012


# Example 089: __slots__ removes the per-instance __dict__
class Slotted:
    __slots__ = ("x", "y")

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y


def test_089_slots() -> None:
    obj = Slotted(1, 2)
    assert (obj.x, obj.y) == (1, 2)
    assert not hasattr(obj, "__dict__")
    with pytest.raises(AttributeError):
        obj.z = 3  # type: ignore[attr-defined]  # only declared slots are allowed


# Example 090: Abstract base classes enforce an interface
class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

    def describe(self) -> str:  # concrete method shared by subclasses
        return f"{type(self).__name__} with area {self.area():.2f}"


class Square(Shape):
    def __init__(self, side: float) -> None:
        self.side = side

    def area(self) -> float:
        return self.side**2


class Incomplete(Shape):
    pass  # forgets to implement area()


def test_090_abstract_base_class() -> None:
    with pytest.raises(TypeError, match="abstract"):
        Shape()  # type: ignore[abstract]
    with pytest.raises(TypeError):
        Incomplete()  # type: ignore[abstract]
    square = Square(3)
    assert square.area() == 9
    assert square.describe() == "Square with area 9.00"
    assert isinstance(square, Shape)

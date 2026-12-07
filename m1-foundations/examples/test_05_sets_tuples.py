"""Sets and tuples: set algebra, frozenset, unpacking, namedtuple, hashability, immutability.

Examples 041-050.
"""

from collections import namedtuple
from typing import NamedTuple

import pytest


# Example 041: Set algebra
def compare(a: set[int], b: set[int]) -> tuple[set[int], set[int], set[int], set[int]]:
    return a | b, a & b, a - b, a ^ b


def test_041_set_algebra() -> None:
    union, inter, diff, sym = compare({1, 2, 3}, {3, 4})
    assert union == {1, 2, 3, 4}
    assert inter == {3}
    assert diff == {1, 2}
    assert sym == {1, 2, 4}
    assert {1, 2} <= {1, 2, 3}  # subset
    assert {1, 2}.isdisjoint({3})


# Example 042: Set methods and deduplication
def unique_in_order(items: list[str]) -> list[str]:
    # set() loses order; dict.fromkeys keeps first-seen order.
    return list(dict.fromkeys(items))


def test_042_set_methods() -> None:
    assert unique_in_order(["b", "a", "b", "c", "a"]) == ["b", "a", "c"]
    s = {1, 2}
    s.add(2)  # no duplicates
    s.add(3)
    s.discard(99)  # silent when missing
    assert s == {1, 2, 3}
    with pytest.raises(KeyError):
        s.remove(99)  # raises when missing
    assert set() != {}  # {} is an empty dict, not an empty set
    assert type({}) is dict


# Example 043: frozenset is an immutable, hashable set
def make_key(tags: list[str]) -> frozenset[str]:
    return frozenset(tags)


def test_043_frozenset() -> None:
    assert make_key(["a", "b"]) == make_key(["b", "a", "a"])  # order/dupes ignored
    cache = {make_key(["x", "y"]): "hit"}
    assert cache[frozenset({"y", "x"})] == "hit"
    with pytest.raises(AttributeError):
        make_key(["a"]).add("b")  # type: ignore[attr-defined]
    with pytest.raises(TypeError):
        {{"a"}: 1}  # a plain set is unhashable


# Example 044: Tuple packing and unpacking
def min_max(values: list[int]) -> tuple[int, int]:
    return min(values), max(values)  # parentheses are optional


def test_044_tuple_unpacking() -> None:
    low, high = min_max([4, 1, 9])
    assert (low, high) == (1, 9)
    point = 1, 2  # the comma makes the tuple
    assert point == (1, 2)
    assert type((5)) is int  # parentheses alone do not
    assert type((5,)) is tuple
    (a, b), c = (1, 2), 3  # nested unpacking
    assert (a, b, c) == (1, 2, 3)


# Example 045: namedtuple gives named fields
Point = namedtuple("Point", ["x", "y"])


class Employee(NamedTuple):
    name: str
    salary: int = 0


def move_right(p: Point, dx: int) -> Point:
    return p._replace(x=p.x + dx)  # tuples are immutable: build a new one


def test_045_namedtuple() -> None:
    p = Point(1, 2)
    assert move_right(p, 5) == Point(6, 2)
    assert p.x == p[0] == 1
    x, y = p  # still unpacks like a tuple
    assert (x, y) == (1, 2)
    assert p._asdict() == {"x": 1, "y": 2}
    emp = Employee("Ana")
    assert emp == ("Ana", 0)  # equal to a plain tuple
    assert Employee._fields == ("name", "salary")
    with pytest.raises(AttributeError):
        p.x = 10  # type: ignore[misc]


# Example 046: Hashability rules
def is_hashable(obj: object) -> bool:
    try:
        hash(obj)
    except TypeError:
        return False
    return True


def test_046_hashability() -> None:
    assert is_hashable("text") and is_hashable(42) and is_hashable((1, 2))
    assert not is_hashable([1, 2]) and not is_hashable({"a": 1}) and not is_hashable({1})
    # A tuple is hashable only if everything inside it is.
    assert not is_hashable((1, [2]))
    assert is_hashable(frozenset({1}))
    assert hash(1) == hash(1.0) and {1: "a"}[1.0] == "a"  # equal => same hash


# Example 047: Star-unpacking
def split_ends(items: tuple[int, ...]) -> tuple[int, tuple[int, ...], int]:
    first, *middle, last = items
    return first, tuple(middle), last  # star target is always a list


def test_047_star_unpacking() -> None:
    assert split_ends((1, 2, 3, 4)) == (1, (2, 3), 4)
    assert split_ends((1, 2)) == (1, (), 2)
    assert (*(1, 2), *[3], *{4}) == (1, 2, 3, 4)
    assert {*"aab"} == {"a", "b"}
    assert {**{"a": 1}, "b": 2} == {"a": 1, "b": 2}
    with pytest.raises(ValueError):
        first, *rest, last = (1,)  # noqa: F841 - needs at least two items


# Example 048: Tuples are immutable, but contents may not be
def try_assign(t: tuple[int, ...]) -> None:
    t[0] = 99  # type: ignore[index]


def test_048_tuple_immutability() -> None:
    with pytest.raises(TypeError):
        try_assign((1, 2))
    t: tuple[int, list[int]] = (1, [2, 3])
    t[1].append(4)  # the tuple still holds the same list object
    assert t == (1, [2, 3, 4])
    t = t + (5,)  # type: ignore[assignment]  # "changing" rebinds to a new tuple
    assert len(t) == 3
    with pytest.raises(TypeError):
        t[1] += [5]  # type: ignore[operator]  # in-place add works, then assignment fails
    assert t[1] == [2, 3, 4, 5]  # ...yet the list WAS mutated


# Example 049: Tuples as dict keys and comparison
def grid_distance(a: tuple[int, int], b: tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def test_049_tuple_keys_and_ordering() -> None:
    assert grid_distance((0, 0), (3, 4)) == 7
    visited = {(0, 0): "start", (1, 0): "next"}
    assert visited[(1, 0)] == "next"
    # Tuples compare lexicographically.
    assert (1, 2, 3) < (1, 3)
    assert (1, "a") < (2, "a")
    assert sorted([(2, "b"), (1, "z"), (2, "a")]) == [(1, "z"), (2, "a"), (2, "b")]
    assert (1, 2).count(1) == 1 and (1, 2).index(2) == 1


# Example 050: Set comprehension and membership speed-up
def common_words(a: str, b: str) -> set[str]:
    return {w for w in a.split() if w in set(b.split())}


def test_050_set_comprehension_and_membership() -> None:
    assert common_words("a b c", "c d a") == {"a", "c"}
    assert {x % 3 for x in range(10)} == {0, 1, 2}
    allowed = frozenset({"red", "green"})  # O(1) membership checks
    assert "red" in allowed and "blue" not in allowed
    assert len({1, 1.0, True}) == 1  # equal hashes and values collapse

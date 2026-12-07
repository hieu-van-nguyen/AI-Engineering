"""Lists: indexing, slicing, sort/sorted with key, copy vs deepcopy, unpacking, gotchas, methods.

Examples 021-030.
"""

import copy
from operator import itemgetter

import pytest


# Example 021: Indexing and negative indexes
def first_and_last(items: list[int]) -> tuple[int, int]:
    return items[0], items[-1]


def test_021_indexing() -> None:
    assert first_and_last([10, 20, 30]) == (10, 30)
    assert [1, 2, 3][-2] == 2
    with pytest.raises(IndexError):
        first_and_last([])


# Example 022: Slicing creates a shallow copy; slice assignment mutates
def middle(items: list[int]) -> list[int]:
    return items[1:-1]


def test_022_slicing() -> None:
    data = [0, 1, 2, 3, 4, 5]
    assert middle(data) == [1, 2, 3, 4]
    assert data[::2] == [0, 2, 4]
    assert data[::-1] == [5, 4, 3, 2, 1, 0]
    copy_of = data[:]
    assert copy_of == data and copy_of is not data
    data[1:3] = ["a", "b", "c"]  # slice assignment may change the length
    assert data == [0, "a", "b", "c", 3, 4, 5]
    del data[::2]
    assert data == ["a", "c", 4]


# Example 023: sort() mutates, sorted() returns a new list
def sort_copy(items: list[int]) -> list[int]:
    return sorted(items, reverse=True)


def test_023_sort_vs_sorted() -> None:
    data = [3, 1, 2]
    assert sort_copy(data) == [3, 2, 1]
    assert data == [3, 1, 2]  # untouched
    result = data.sort()  # in-place, returns None
    assert result is None
    assert data == [1, 2, 3]


# Example 024: Sorting with a key function (stable sort)
def sort_by_length_then_alpha(words: list[str]) -> list[str]:
    return sorted(words, key=lambda w: (len(w), w))


def test_024_sort_with_key() -> None:
    assert sort_by_length_then_alpha(["pear", "fig", "apple", "kiwi"]) == [
        "fig",
        "kiwi",
        "pear",
        "apple",
    ]
    # Sorting is stable: equal keys keep their original relative order.
    people = [("bo", 30), ("al", 25), ("cy", 30)]
    assert sorted(people, key=itemgetter(1)) == [("al", 25), ("bo", 30), ("cy", 30)]
    assert sorted(["b", "A", "c"]) == ["A", "b", "c"]
    assert sorted(["b", "A", "c"], key=str.lower) == ["A", "b", "c"]


# Example 025: Shallow copy shares nested objects
def shallow_copy(grid: list[list[int]]) -> list[list[int]]:
    return list(grid)  # same as grid.copy() or grid[:]


def test_025_shallow_copy() -> None:
    grid = [[1, 2], [3, 4]]
    dup = shallow_copy(grid)
    dup.append([5, 6])  # outer list is independent
    assert len(grid) == 2
    dup[0][0] = 99  # inner lists are SHARED
    assert grid[0][0] == 99


# Example 026: deepcopy duplicates nested structure
def deep_copy(grid: list[list[int]]) -> list[list[int]]:
    return copy.deepcopy(grid)


def test_026_deepcopy() -> None:
    grid = [[1, 2], [3, 4]]
    dup = deep_copy(grid)
    dup[0][0] = 99
    assert grid == [[1, 2], [3, 4]]
    assert dup[0] is not grid[0]


# Example 027: Unpacking, star-unpacking and swapping
def head_and_tail(items: list[int]) -> tuple[int, list[int]]:
    head, *tail = items
    return head, tail


def test_027_unpacking() -> None:
    assert head_and_tail([1, 2, 3]) == (1, [2, 3])
    first, *middle_items, last = [1, 2, 3, 4, 5]
    assert (first, middle_items, last) == (1, [2, 3, 4], 5)
    a, b = 1, 2
    a, b = b, a
    assert (a, b) == (2, 1)
    with pytest.raises(ValueError):
        x, y = [1, 2, 3]  # noqa: F841 - too many values
    assert [*range(3), *"ab"] == [0, 1, 2, "a", "b"]


# Example 028: Gotcha: multiplying a list of lists aliases the rows
def make_grid_wrong(rows: int, cols: int) -> list[list[int]]:
    return [[0] * cols] * rows  # same inner list repeated!


def make_grid_right(rows: int, cols: int) -> list[list[int]]:
    return [[0] * cols for _ in range(rows)]


def test_028_list_multiplication_gotcha() -> None:
    wrong = make_grid_wrong(2, 2)
    wrong[0][0] = 1
    assert wrong == [[1, 0], [1, 0]]  # both rows changed
    right = make_grid_right(2, 2)
    right[0][0] = 1
    assert right == [[1, 0], [0, 0]]


# Example 029: Gotcha: mutable default arguments and aliasing
def append_item(item: int, bucket: list[int] | None = None) -> list[int]:
    # Use None as the default; `bucket: list = []` would be shared across calls.
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket


def test_029_mutation_gotchas() -> None:
    assert append_item(1) == [1]
    assert append_item(2) == [2]  # fresh list each call
    a = [1, 2]
    b = a  # alias, not a copy
    b.append(3)
    assert a == [1, 2, 3] and a is b
    # += on a list mutates in place; + creates a new list.
    c = a
    c += [4]
    assert a == [1, 2, 3, 4]
    c = c + [5]
    assert a == [1, 2, 3, 4] and c == [1, 2, 3, 4, 5]


# Example 030: Core list methods
def apply_ops(items: list[int]) -> list[int]:
    items.append(4)
    items.extend([5, 6])
    items.insert(0, 0)
    items.remove(5)  # removes first matching value
    items.pop()  # removes and returns the last item
    return items


def test_030_list_methods() -> None:
    assert apply_ops([1, 2, 3]) == [0, 1, 2, 3, 4]
    data = [3, 1, 3, 2]
    assert data.index(3) == 0
    assert data.count(3) == 2
    data.reverse()
    assert data == [2, 3, 1, 3]
    assert data.pop(0) == 2
    data.clear()
    assert data == []
    with pytest.raises(ValueError):
        [1].remove(99)
    with pytest.raises(IndexError):
        [].pop()

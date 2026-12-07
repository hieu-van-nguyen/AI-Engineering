"""Comprehensions and generators.

Topic: list/dict/set comprehensions, nested and conditional forms, generator
expressions, yield, yield from, send(), and lazy evaluation (no itertools).

Examples 051-060.
"""

from collections.abc import Generator, Iterator

import pytest


# Example 051: List comprehension builds a new list from an iterable
def squares(numbers: list[int]) -> list[int]:
    return [n * n for n in numbers]


def test_051_list_comprehension() -> None:
    assert squares([1, 2, 3, 4]) == [1, 4, 9, 16]
    assert squares([]) == []


# Example 052: Dict comprehension maps keys to computed values
def word_lengths(words: list[str]) -> dict[str, int]:
    return {word: len(word) for word in words}


def test_052_dict_comprehension() -> None:
    assert word_lengths(["a", "bb", "ccc"]) == {"a": 1, "bb": 2, "ccc": 3}
    # Duplicate keys collapse: the last assignment wins, order of first insertion stays.
    assert word_lengths(["x", "yy", "x"]) == {"x": 1, "yy": 2}


# Example 053: Set comprehension removes duplicates
def unique_first_letters(words: list[str]) -> set[str]:
    return {word[0].lower() for word in words}


def test_053_set_comprehension() -> None:
    assert unique_first_letters(["Apple", "avocado", "Banana", "blueberry", "Cherry"]) == {
        "a",
        "b",
        "c",
    }


# Example 054: Nested comprehensions (flatten and transpose)
def flatten(matrix: list[list[int]]) -> list[int]:
    # Read the for-clauses left to right, exactly like nested for-loops.
    return [value for row in matrix for value in row]


def transpose(matrix: list[list[int]]) -> list[list[int]]:
    # Here the inner comprehension is the *expression*, so it builds each new row.
    return [[row[i] for row in matrix] for i in range(len(matrix[0]))]


def test_054_nested_comprehension() -> None:
    matrix = [[1, 2, 3], [4, 5, 6]]
    assert flatten(matrix) == [1, 2, 3, 4, 5, 6]
    assert transpose(matrix) == [[1, 4], [2, 5], [3, 6]]


# Example 055: Conditional comprehensions (filter with if, choose with if/else)
def classify(numbers: list[int]) -> tuple[list[int], list[str]]:
    evens = [n for n in numbers if n % 2 == 0]  # trailing "if" filters items out
    labels = ["even" if n % 2 == 0 else "odd" for n in numbers]  # ternary keeps every item
    return evens, labels


def test_055_conditional_comprehension() -> None:
    evens, labels = classify([1, 2, 3, 4])
    assert evens == [2, 4]
    assert labels == ["odd", "even", "odd", "even"]


# Example 056: Generator expression yields items one at a time
def sum_of_squares(limit: int) -> int:
    # No list is built: sum() pulls values from the generator one by one.
    return sum(n * n for n in range(limit))


def test_056_generator_expression() -> None:
    gen = (n * 2 for n in range(3))
    assert not isinstance(gen, list)
    assert next(gen) == 0
    assert list(gen) == [2, 4]  # only the remaining items are left
    assert list(gen) == []  # generators are single-use
    assert sum_of_squares(4) == 0 + 1 + 4 + 9


# Example 057: A generator function uses yield to produce values lazily
def countdown(start: int) -> Generator[int]:
    while start > 0:
        yield start
        start -= 1


def test_057_yield_generator_function() -> None:
    gen = countdown(3)
    assert next(gen) == 3
    assert next(gen) == 2
    assert next(gen) == 1
    with pytest.raises(StopIteration):  # exhausted generators raise StopIteration
        next(gen)
    assert list(countdown(0)) == []


# Example 058: yield from delegates to a sub-iterator
def chain_two(first: list[int], second: list[int]) -> Generator[int]:
    yield from first
    yield from second


def flatten_deep(items: list[object]) -> Generator[int]:
    for item in items:
        if isinstance(item, list):
            yield from flatten_deep(item)  # recursive delegation
        elif isinstance(item, int):
            yield item


def test_058_yield_from() -> None:
    assert list(chain_two([1, 2], [3])) == [1, 2, 3]
    assert list(flatten_deep([1, [2, [3, 4]], 5])) == [1, 2, 3, 4, 5]


# Example 059: send() pushes a value into a running generator
def running_total() -> Generator[int, int, None]:
    total = 0
    while True:
        # "yield" is an expression: it hands out total, then receives the sent value.
        value = yield total
        total += value


def test_059_generator_send() -> None:
    gen = running_total()
    assert next(gen) == 0  # prime the generator: run up to the first yield
    assert gen.send(5) == 5
    assert gen.send(10) == 15
    assert gen.send(-3) == 12
    gen.close()  # raises GeneratorExit inside the generator, ending the loop


# Example 060: Lazy evaluation - nothing runs until you iterate
def noisy_numbers(log: list[str]) -> Iterator[int]:
    for n in range(3):
        log.append(f"produce {n}")
        yield n


def test_060_lazy_evaluation() -> None:
    log: list[str] = []
    gen = noisy_numbers(log)
    assert log == []  # creating the generator runs none of its body
    assert next(gen) == 0
    assert log == ["produce 0"]  # only as much work as was asked for
    assert list(gen) == [1, 2]
    assert log == ["produce 0", "produce 1", "produce 2"]

    # A list comprehension is eager; the equivalent generator expression is not.
    calls: list[int] = []

    def record(n: int) -> int:
        calls.append(n)
        return n

    eager = [record(n) for n in range(3)]
    assert calls == [0, 1, 2] and eager == [0, 1, 2]
    calls.clear()
    lazy = (record(n) for n in range(3))
    assert calls == []
    assert next(lazy) == 0
    assert calls == [0]

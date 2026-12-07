"""Topic: collections (Counter, defaultdict, deque, ChainMap) and itertools.

Examples 101-110. Each example defines a tiny piece of code, then tests it.
"""

from collections import ChainMap, Counter, defaultdict, deque
from collections.abc import Iterator
from itertools import (
    accumulate,
    batched,
    chain,
    groupby,
    islice,
    pairwise,
    permutations,
    product,
    zip_longest,
)

import pytest


def word_counts(text: str) -> Counter[str]:
    return Counter(text.split())


# Example 101: Counter tallies items and supports most_common and arithmetic
def test_101_counter_basics() -> None:
    counts = word_counts("a b a c b a")
    assert counts["a"] == 3
    assert counts["missing"] == 0  # Counter returns 0 instead of KeyError
    assert counts.most_common(2) == [("a", 3), ("b", 2)]

    # Counters can be added; subtraction drops zero/negative results.
    other = Counter({"a": 1, "z": 5})
    assert (counts + other)["a"] == 4
    assert (counts - other) == Counter({"a": 2, "b": 2, "c": 1})


def group_by_length(words: list[str]) -> dict[int, list[str]]:
    groups: defaultdict[int, list[str]] = defaultdict(list)
    for word in words:
        groups[len(word)].append(word)  # missing key -> new empty list
    return dict(groups)


# Example 102: defaultdict(list) builds groups without key-existence checks
def test_102_defaultdict_grouping() -> None:
    result = group_by_length(["hi", "yo", "cat", "dog", "bird"])
    assert result == {2: ["hi", "yo"], 3: ["cat", "dog"], 4: ["bird"]}

    # Reading a missing key *creates* it - a classic gotcha.
    d: defaultdict[str, int] = defaultdict(int)
    assert d["x"] == 0
    assert "x" in d


def last_n(items: list[int], n: int) -> list[int]:
    window: deque[int] = deque(maxlen=n)  # old items fall off the left
    for item in items:
        window.append(item)
    return list(window)


# Example 103: deque with maxlen is a sliding window; appendleft/rotate are O(1)
def test_103_deque_window_and_rotate() -> None:
    assert last_n([1, 2, 3, 4, 5], 3) == [3, 4, 5]

    d = deque([1, 2, 3])
    d.appendleft(0)
    assert list(d) == [0, 1, 2, 3]
    d.rotate(1)  # positive rotates right
    assert list(d) == [3, 0, 1, 2]
    assert d.popleft() == 3


def build_settings(cli: dict[str, str], env: dict[str, str]) -> ChainMap[str, str]:
    defaults = {"mode": "dev", "level": "info"}
    return ChainMap(cli, env, defaults)  # first mapping wins on lookup


# Example 104: ChainMap layers dicts; lookups search in order, writes hit the first
def test_104_chainmap_layers() -> None:
    cli: dict[str, str] = {"level": "debug"}
    env: dict[str, str] = {"mode": "prod"}
    settings = build_settings(cli, env)

    assert settings["level"] == "debug"  # from cli
    assert settings["mode"] == "prod"  # from env
    settings["extra"] = "1"  # writes go to the first map only
    assert cli["extra"] == "1"
    assert "extra" not in env


def first_n_of_all(n: int, *iterables: list[int]) -> list[int]:
    return list(islice(chain(*iterables), n))


# Example 105: chain concatenates iterables lazily; islice slices any iterator
def test_105_chain_and_islice() -> None:
    assert first_n_of_all(4, [1, 2], [3, 4], [5, 6]) == [1, 2, 3, 4]
    # islice(iterable, start, stop, step) works like slicing but on iterators.
    assert list(islice(range(100), 2, 10, 3)) == [2, 5, 8]
    # chain.from_iterable takes a single iterable of iterables.
    assert list(chain.from_iterable([[1], [2, 3]])) == [1, 2, 3]


def run_lengths(text: str) -> list[tuple[str, int]]:
    return [(key, len(list(group))) for key, group in groupby(text)]


# Example 106: groupby groups only *consecutive* equal keys (sort first to group all)
def test_106_groupby_consecutive() -> None:
    assert run_lengths("aaabbaa") == [("a", 3), ("b", 2), ("a", 2)]

    words = ["apple", "avocado", "banana", "blueberry", "cherry"]
    by_letter = {k: list(g) for k, g in groupby(words, key=lambda w: w[0])}
    assert by_letter == {
        "a": ["apple", "avocado"],
        "b": ["banana", "blueberry"],
        "c": ["cherry"],
    }

    # Unsorted input yields repeated keys.
    assert [k for k, _ in groupby("abab")] == ["a", "b", "a", "b"]


def grid_points(width: int, height: int) -> list[tuple[int, int]]:
    return list(product(range(width), range(height)))


# Example 107: product is a nested loop; permutations orders r items from a pool
def test_107_product_and_permutations() -> None:
    assert grid_points(2, 2) == [(0, 0), (0, 1), (1, 0), (1, 1)]
    assert len(list(product("ab", repeat=3))) == 8  # 2 ** 3

    perms = list(permutations("abc", 2))
    assert len(perms) == 6  # 3 * 2
    assert perms[0] == ("a", "b")
    assert ("b", "a") in perms  # order matters, unlike combinations


def running_max(values: list[int]) -> list[int]:
    return list(accumulate(values, max))


# Example 108: accumulate yields running totals (or any binary function's results)
def test_108_accumulate() -> None:
    assert list(accumulate([1, 2, 3, 4])) == [1, 3, 6, 10]  # default is addition
    assert running_max([3, 1, 4, 1, 5, 2]) == [3, 3, 4, 4, 5, 5]
    assert list(accumulate([1, 2, 3], initial=100)) == [100, 101, 103, 106]


def pair_up(left: list[int], right: list[int]) -> list[tuple[int | None, int | None]]:
    return list(zip_longest(left, right))


# Example 109: zip stops at the shortest input; zip_longest pads with a fill value
def test_109_zip_longest() -> None:
    assert list(zip([1, 2, 3], [10])) == [(1, 10)]  # silently truncated
    assert pair_up([1, 2, 3], [10]) == [(1, 10), (2, None), (3, None)]
    assert list(zip_longest("ab", "xyz", fillvalue="-")) == [
        ("a", "x"),
        ("b", "y"),
        ("-", "z"),
    ]
    # zip(strict=True) raises instead of truncating.
    with pytest.raises(ValueError):
        list(zip([1, 2], [1], strict=True))


def deltas(values: list[int]) -> list[int]:
    return [b - a for a, b in pairwise(values)]


def chunks(values: str, size: int) -> Iterator[tuple[str, ...]]:
    return batched(values, size)


# Example 110: pairwise gives overlapping neighbours; batched gives fixed-size chunks
def test_110_pairwise_and_batched() -> None:
    assert list(pairwise("abcd")) == [("a", "b"), ("b", "c"), ("c", "d")]
    assert deltas([1, 4, 9, 16]) == [3, 5, 7]

    assert list(chunks("abcdefg", 3)) == [("a", "b", "c"), ("d", "e", "f"), ("g",)]
    # The last chunk may be short unless strict=True (Python 3.13+).
    with pytest.raises(ValueError):
        list(batched("abcde", 2, strict=True))

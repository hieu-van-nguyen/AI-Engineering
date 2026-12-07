"""Dicts: get/setdefault, merge, comprehensions, ordering, items iteration, nested access, views.

Examples 031-040.
"""

import pytest


# Example 031: get() avoids KeyError
def lookup(config: dict[str, int], key: str) -> int:
    return config.get(key, -1)


def test_031_get_with_default() -> None:
    config = {"retries": 3}
    assert lookup(config, "retries") == 3
    assert lookup(config, "timeout") == -1
    assert config.get("missing") is None
    with pytest.raises(KeyError):
        config["missing"]
    assert config == {"retries": 3}  # get() never inserts


# Example 032: setdefault inserts when missing
def group_by_first_letter(words: list[str]) -> dict[str, list[str]]:
    groups: dict[str, list[str]] = {}
    for word in words:
        groups.setdefault(word[0], []).append(word)
    return groups


def test_032_setdefault() -> None:
    assert group_by_first_letter(["apple", "avocado", "banana"]) == {
        "a": ["apple", "avocado"],
        "b": ["banana"],
    }
    d: dict[str, int] = {"x": 1}
    assert d.setdefault("x", 99) == 1  # existing value wins
    assert d.setdefault("y", 2) == 2
    assert d == {"x": 1, "y": 2}


# Example 033: Merging with | and |=
def merge_settings(defaults: dict[str, int], overrides: dict[str, int]) -> dict[str, int]:
    return defaults | overrides  # right-hand side wins on conflicts


def test_033_merge_operator() -> None:
    defaults = {"a": 1, "b": 2}
    overrides = {"b": 20, "c": 30}
    assert merge_settings(defaults, overrides) == {"a": 1, "b": 20, "c": 30}
    assert defaults == {"a": 1, "b": 2}  # | builds a new dict
    defaults |= overrides  # in-place update
    assert defaults == {"a": 1, "b": 20, "c": 30}
    assert {**{"a": 1}, **{"a": 2}} == {"a": 2}  # unpacking alternative


# Example 034: Dict comprehensions
def invert(mapping: dict[str, int]) -> dict[int, str]:
    return {v: k for k, v in mapping.items()}


def test_034_dict_comprehension() -> None:
    assert invert({"a": 1, "b": 2}) == {1: "a", 2: "b"}
    squares = {n: n * n for n in range(4)}
    assert squares == {0: 0, 1: 1, 2: 4, 3: 9}
    evens = {k: v for k, v in squares.items() if k % 2 == 0}
    assert evens == {0: 0, 2: 4}
    # Duplicate keys: the last value wins.
    assert invert({"a": 1, "b": 1}) == {1: "b"}


# Example 035: Counting by hand (no defaultdict/Counter needed)
def count_chars(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for ch in text:
        counts[ch] = counts.get(ch, 0) + 1
    return counts


def test_035_manual_counting() -> None:
    assert count_chars("banana") == {"b": 1, "a": 3, "n": 2}
    assert count_chars("") == {}
    assert dict.fromkeys(["a", "b"], 0) == {"a": 0, "b": 0}


# Example 036: Insertion order is preserved
def keys_in_order(pairs: list[tuple[str, int]]) -> list[str]:
    return list(dict(pairs))


def test_036_insertion_order() -> None:
    assert keys_in_order([("z", 1), ("a", 2), ("m", 3)]) == ["z", "a", "m"]
    d = {"x": 1, "y": 2}
    d["x"] = 100  # updating keeps the original position
    assert list(d) == ["x", "y"]
    del d["x"]
    d["x"] = 1  # re-inserting moves it to the end
    assert list(d) == ["y", "x"]
    # Equality ignores order for plain dicts.
    assert {"a": 1, "b": 2} == {"b": 2, "a": 1}
    assert list(reversed({"a": 1, "b": 2})) == ["b", "a"]


# Example 037: Iterating with items(), keys(), values()
def total_value(prices: dict[str, float]) -> float:
    return sum(prices.values())


def test_037_items_iteration() -> None:
    prices = {"tea": 2.5, "cake": 4.0}
    assert total_value(prices) == pytest.approx(6.5)
    lines = [f"{name}={price}" for name, price in prices.items()]
    assert lines == ["tea=2.5", "cake=4.0"]
    assert [i for i, _ in enumerate(prices)] == [0, 1]
    assert sorted(prices.items(), key=lambda kv: kv[1], reverse=True)[0][0] == "cake"
    # Changing the size while iterating is an error.
    with pytest.raises(RuntimeError):
        for key in prices:
            prices[key + "!"] = 0.0


# Example 038: Safe nested access
def deep_get(data: dict[str, object], path: list[str], default: object = None) -> object:
    current: object = data
    for key in path:
        if not isinstance(current, dict) or key not in current:
            return default
        current = current[key]
    return current


def test_038_nested_access() -> None:
    data: dict[str, object] = {"user": {"profile": {"name": "Ana"}}}
    assert deep_get(data, ["user", "profile", "name"]) == "Ana"
    assert deep_get(data, ["user", "email"], "n/a") == "n/a"
    assert deep_get(data, ["user", "profile", "name", "first"]) is None
    # Chained .get with {} fallbacks is a common shortcut.
    assert data.get("user", {}).get("settings", {}).get("theme") is None  # type: ignore[attr-defined]


# Example 039: Dict views are live
def view_demo(d: dict[str, int]) -> tuple[list[str], list[int]]:
    keys = d.keys()
    values = d.values()
    d["new"] = 3  # views reflect later changes
    return list(keys), list(values)


def test_039_dict_views() -> None:
    assert view_demo({"a": 1, "b": 2}) == (["a", "b", "new"], [1, 2, 3])
    d = {"a": 1, "b": 2}
    assert d.keys() & {"b", "c"} == {"b"}  # keys() behaves like a set
    assert d.keys() - {"a"} == {"b"}
    assert ("a", 1) in d.items()
    with pytest.raises(TypeError):
        d.values()[0]  # type: ignore[index]  # views are not indexable


# Example 040: Removing entries: pop, popitem, del
def drop_keys(d: dict[str, int], keys: list[str]) -> dict[str, int]:
    return {k: v for k, v in d.items() if k not in keys}


def test_040_removing_entries() -> None:
    d = {"a": 1, "b": 2, "c": 3}
    assert drop_keys(d, ["a"]) == {"b": 2, "c": 3}
    assert d.pop("a") == 1
    assert d.pop("zzz", None) is None  # default avoids KeyError
    assert d.popitem() == ("c", 3)  # LIFO since Python 3.7
    del d["b"]
    assert d == {}
    with pytest.raises(KeyError):
        d.popitem()

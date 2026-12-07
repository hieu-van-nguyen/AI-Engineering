"""Topic: plain `assert` statements and pytest's assertion introspection.

Examples 151-160. pytest rewrites `assert` so a failure shows both sides of the
comparison, so no `assertEqual`-style helpers are needed.
"""


# Example 151: Plain assert on numbers and strings
def shout(text: str) -> str:
    return text.upper() + "!"


def test_151_assert_values_and_strings() -> None:
    assert 2 + 2 == 4
    assert shout("hi") == "HI!"
    assert shout("hi") != "hi!"  # case matters


# Example 152: Asserting on containers (length, membership, indexing)
def first_three_primes() -> list[int]:
    return [2, 3, 5]


def test_152_assert_containers() -> None:
    primes = first_three_primes()
    assert len(primes) == 3
    assert 5 in primes
    assert 4 not in primes
    assert primes[0] == 2
    assert primes[-1] == 5


# Example 153: Asserting None and isinstance
def find_user(name: str) -> dict[str, str] | None:
    users = {"ada": {"name": "ada", "role": "admin"}}
    return users.get(name)


def test_153_assert_none_and_isinstance() -> None:
    assert find_user("nobody") is None  # use `is None`, not `== None`
    found = find_user("ada")
    assert found is not None  # also narrows the type for mypy
    assert isinstance(found, dict)
    assert found["role"] == "admin"


# Example 154: Assert with a custom failure message
def apply_discount(price: float, percent: int) -> float:
    return price * (100 - percent) / 100


def test_154_assert_with_message() -> None:
    result = apply_discount(200.0, 25)
    # The text after the comma is only shown when the assertion fails.
    assert result == 150.0, f"expected 150.0 after 25% off 200.0, got {result}"


# Example 155: Chained comparisons
def clamp(value: int, low: int, high: int) -> int:
    return max(low, min(value, high))


def test_155_chained_comparisons() -> None:
    result = clamp(42, 0, 10)
    assert 0 <= result <= 10  # Python chains: (0 <= result) and (result <= 10)
    assert clamp(-5, 0, 10) == 0 < clamp(3, 0, 10) < 10


# Example 156: Comparing dicts, lists and sets
def build_inventory() -> dict[str, int]:
    return {"apple": 3, "pear": 1}


def test_156_compare_dicts_lists_sets() -> None:
    assert build_inventory() == {"pear": 1, "apple": 3}  # dict order is ignored
    assert [1, 2, 3] != [3, 2, 1]  # list order matters
    assert {1, 2, 3} == {3, 2, 1}  # set order does not exist
    assert {1, 2} <= {1, 2, 3}  # subset
    assert set(build_inventory()) == {"apple", "pear"}  # keys as a set


# Example 157: any() and all() for collection-wide checks
def scores() -> list[int]:
    return [72, 85, 90, 64]


def test_157_any_and_all() -> None:
    assert all(0 <= s <= 100 for s in scores())  # every score is valid
    assert any(s >= 90 for s in scores())  # at least one top score
    assert not all(s >= 70 for s in scores())  # 64 breaks the rule
    assert all([])  # all() of nothing is True (vacuous truth)
    assert not any([])


# Example 158: Truthiness of empty and non-empty values
def parse_tags(raw: str) -> list[str]:
    return [t for t in raw.split(",") if t]


def test_158_truthiness() -> None:
    assert not parse_tags("")  # empty list is falsy
    assert parse_tags("a,b")  # non-empty list is truthy
    assert not 0
    assert not ""
    assert not None
    assert "0"  # a non-empty string is truthy, even "0"


# Example 159: `is` versus `==`
def copy_list(items: list[int]) -> list[int]:
    return list(items)


def test_159_is_versus_equality() -> None:
    original = [1, 2, 3]
    copied = copy_list(original)
    assert copied == original  # same contents
    assert copied is not original  # different objects
    alias = original
    assert alias is original  # same object
    # Use `is` only for singletons (None, True, False) and identity checks.


# Example 160: Sorted comparisons, string containment, boolean expressions
def normalise_names(names: list[str]) -> list[str]:
    return [n.strip().title() for n in names]


def test_160_sorted_containment_and_boolean_expressions() -> None:
    names = normalise_names(["  zoe", "adam ", "mia"])
    assert sorted(names) == ["Adam", "Mia", "Zoe"]  # ignore incoming order
    assert names == sorted(names, key=lambda n: ["Zoe", "Adam", "Mia"].index(n))
    assert "dam" in names[1]  # substring containment
    assert "Z" not in names[1]
    assert names[0].startswith("Z") and not names[0].endswith("z")
    assert (len(names) > 2 or names == []) and not (len(names) > 5)

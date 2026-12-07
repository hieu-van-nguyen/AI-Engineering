"""Test design patterns.

Topic: arrange/act/assert, injected clocks and sleeps, Protocol-based fakes,
seeded property-style loops, golden tables, round-trips, idempotence,
boundary values and invariants.

Examples 291-300.
"""

import random
from collections import Counter
from collections.abc import Callable
from typing import Protocol

import pytest


# ---------------------------------------------------------------------------
# Example 291: arrange / act / assert
# ---------------------------------------------------------------------------
def apply_discount(price: float, percent: float) -> float:
    return round(price * (1 - percent / 100), 2)


def test_291_arrange_act_assert() -> None:
    # Arrange
    price, percent = 80.0, 25.0
    # Act
    result = apply_discount(price, percent)
    # Assert
    assert result == 60.0


# ---------------------------------------------------------------------------
# Example 292: fake clock injection
# ---------------------------------------------------------------------------
class TtlCache:
    def __init__(self, ttl: float, clock: Callable[[], float]) -> None:
        self._ttl = ttl
        self._clock = clock  # injected, so tests control "now"
        self._data: dict[str, tuple[float, str]] = {}

    def put(self, key: str, value: str) -> None:
        self._data[key] = (self._clock(), value)

    def get(self, key: str) -> str | None:
        entry = self._data.get(key)
        if entry is None:
            return None
        stored_at, value = entry
        return value if self._clock() - stored_at < self._ttl else None


class FakeClock:
    def __init__(self, now: float = 0.0) -> None:
        self.now = now

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


def test_292_fake_clock_injection() -> None:
    clock = FakeClock()
    cache = TtlCache(ttl=10, clock=clock)
    cache.put("k", "v")
    clock.advance(9.9)
    assert cache.get("k") == "v"
    clock.advance(0.1)  # exactly at the ttl boundary: expired, no real waiting
    assert cache.get("k") is None


# ---------------------------------------------------------------------------
# Example 293: fake sleep injection for retry logic
# ---------------------------------------------------------------------------
def retry[T](
    func: Callable[[], T],
    attempts: int,
    base_delay: float,
    sleep: Callable[[float], None],
) -> T:
    for attempt in range(attempts):
        try:
            return func()
        except ConnectionError:
            if attempt == attempts - 1:
                raise
            sleep(base_delay * 2**attempt)  # exponential backoff
    raise AssertionError("unreachable")


def test_293_fake_sleep_for_retry() -> None:
    slept: list[float] = []
    calls = {"n": 0}

    def flaky() -> str:
        calls["n"] += 1
        if calls["n"] < 3:
            raise ConnectionError("down")
        return "up"

    assert retry(flaky, attempts=5, base_delay=0.5, sleep=slept.append) == "up"
    assert slept == [0.5, 1.0]  # the backoff schedule is asserted, nothing slept


# ---------------------------------------------------------------------------
# Example 294: dependency injection with a Protocol-typed fake
# ---------------------------------------------------------------------------
class Notifier(Protocol):
    def send(self, to: str, message: str) -> None: ...


class OrderService:
    def __init__(self, notifier: Notifier) -> None:
        self._notifier = notifier

    def place(self, customer: str, total: float) -> str:
        self._notifier.send(customer, f"order of {total:.2f} confirmed")
        return "placed"


class FakeNotifier:
    # No inheritance needed: matching the Protocol's shape is enough.
    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []

    def send(self, to: str, message: str) -> None:
        self.sent.append((to, message))


def test_294_protocol_fake_injection() -> None:
    notifier = FakeNotifier()
    service = OrderService(notifier)
    assert service.place("ada@example.invalid", 12.5) == "placed"
    assert notifier.sent == [("ada@example.invalid", "order of 12.50 confirmed")]


# ---------------------------------------------------------------------------
# Example 295: seeded-random, property-style loop
# ---------------------------------------------------------------------------
def clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


def test_295_seeded_random_property_loop() -> None:
    rng = random.Random(20260101)  # fixed seed: random but reproducible
    for _ in range(200):
        low = rng.randint(-50, 50)
        high = low + rng.randint(0, 100)
        value = rng.randint(-200, 200)
        result = clamp(value, low, high)
        assert low <= result <= high  # property: always inside the range
        if low <= value <= high:
            assert result == value  # property: in-range values are unchanged


# ---------------------------------------------------------------------------
# Example 296: golden / expected-table test using a dict
# ---------------------------------------------------------------------------
def to_roman(n: int) -> str:
    numerals = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
        (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    ]  # fmt: skip
    out: list[str] = []
    for value, symbol in numerals:
        count, n = divmod(n, value)
        out.append(symbol * count)
    return "".join(out)


GOLDEN_ROMAN: dict[int, str] = {1: "I", 4: "IV", 9: "IX", 14: "XIV", 40: "XL", 1994: "MCMXCIV"}


def test_296_golden_table() -> None:
    actual = {n: to_roman(n) for n in GOLDEN_ROMAN}
    # Comparing whole dicts gives a readable diff of every mismatching entry.
    assert actual == GOLDEN_ROMAN


# ---------------------------------------------------------------------------
# Example 297: round-trip (encode then decode returns the input)
# ---------------------------------------------------------------------------
def rle_encode(text: str) -> list[tuple[str, int]]:
    runs: list[tuple[str, int]] = []
    for ch in text:
        if runs and runs[-1][0] == ch:
            runs[-1] = (ch, runs[-1][1] + 1)
        else:
            runs.append((ch, 1))
    return runs


def rle_decode(runs: list[tuple[str, int]]) -> str:
    return "".join(ch * count for ch, count in runs)


def test_297_round_trip() -> None:
    rng = random.Random(7)
    samples = ["", "a", "aaabcc", "abc"] + [
        "".join(rng.choice("ab") for _ in range(rng.randint(0, 30))) for _ in range(50)
    ]
    for text in samples:
        assert rle_decode(rle_encode(text)) == text
    assert rle_encode("aaab") == [("a", 3), ("b", 1)]


# ---------------------------------------------------------------------------
# Example 298: idempotence (applying twice equals applying once)
# ---------------------------------------------------------------------------
def normalize_spaces(text: str) -> str:
    return " ".join(text.split())


@pytest.mark.parametrize("text", ["  a   b ", "x", "", "\ttabs\nand   newlines  "])
def test_298_idempotence(text: str) -> None:
    once = normalize_spaces(text)
    assert normalize_spaces(once) == once


# ---------------------------------------------------------------------------
# Example 299: boundary-value tests
# ---------------------------------------------------------------------------
def letter_grade(score: int) -> str:
    if not 0 <= score <= 100:
        raise ValueError(f"score out of range: {score}")
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 60:
        return "C"
    return "F"


@pytest.mark.parametrize(
    ("score", "grade"),
    [(0, "F"), (59, "F"), (60, "C"), (79, "C"), (80, "B"), (89, "B"), (90, "A"), (100, "A")],
)
def test_299_boundary_values(score: int, grade: str) -> None:
    # Test on each side of every threshold, plus both ends of the valid range.
    assert letter_grade(score) == grade
    for invalid in (-1, 101):
        with pytest.raises(ValueError, match="out of range"):
            letter_grade(invalid)


# ---------------------------------------------------------------------------
# Example 300: invariant checks on sorting
# ---------------------------------------------------------------------------
def insertion_sort(items: list[int]) -> list[int]:
    result = list(items)
    for i in range(1, len(result)):
        current = result[i]
        j = i - 1
        while j >= 0 and result[j] > current:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current
    return result


def test_300_sorting_invariants() -> None:
    rng = random.Random(300)
    for _ in range(100):
        data = [rng.randint(-20, 20) for _ in range(rng.randint(0, 25))]
        original = list(data)
        result = insertion_sort(data)
        assert len(result) == len(original)  # invariant: same length
        assert Counter(result) == Counter(original)  # invariant: a permutation
        assert all(a <= b for a, b in zip(result, result[1:]))  # invariant: ordered
        assert data == original  # invariant: input not mutated
        assert insertion_sort(result) == result  # invariant: idempotent

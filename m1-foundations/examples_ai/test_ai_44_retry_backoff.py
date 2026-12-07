"""Resilience patterns for LLM API calls: retries, backoff, jitter, breakers, rate limits.

AI Examples 431-440.

Provider APIs fail with 429s, 5xx errors and timeouts. Every pattern here takes an injected
`sleep` or `clock`, so tests run instantly and deterministically (no real sleeping).

Run with: pytest m1-foundations/examples_ai/test_ai_44_retry_backoff.py -q
"""

import functools
import hashlib
import json
import random
from collections.abc import Callable
from typing import Any

import pytest


class TransientError(Exception):
    """A failure worth retrying (timeout, 503, connection reset)."""


# AI Example 431: A retry decorator with a fixed number of attempts
def retry[**P, R](attempts: int) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(fn: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            last_error: Exception | None = None
            for _ in range(attempts):
                try:
                    return fn(*args, **kwargs)
                except Exception as exc:
                    last_error = exc
            assert last_error is not None
            raise last_error

        return wrapper

    return decorator


def test_431_retry_decorator_attempts() -> None:
    calls: list[int] = []

    @retry(attempts=3)
    def flaky_call() -> str:
        calls.append(1)
        if len(calls) < 3:
            raise TransientError("503")
        return "completion"

    assert flaky_call() == "completion"
    assert len(calls) == 3  # two failures then success
    assert flaky_call.__name__ == "flaky_call"  # functools.wraps keeps the metadata


# AI Example 432: Exponential backoff delays, computed and recorded via injectable sleep
def backoff_delay(attempt: int, base: float = 0.5, factor: float = 2.0, cap: float = 30.0) -> float:
    """Delay before retry number `attempt` (0-based), doubling each time up to `cap`."""
    return min(cap, base * factor**attempt)


def call_with_backoff[R](
    fn: Callable[[], R],
    attempts: int,
    sleep: Callable[[float], None],
    base: float = 0.5,
) -> R:
    for attempt in range(attempts):
        try:
            return fn()
        except TransientError:
            if attempt == attempts - 1:
                raise
            sleep(backoff_delay(attempt, base=base))
    raise AssertionError("unreachable when attempts >= 1")


def test_432_exponential_backoff_with_recorded_sleep() -> None:
    assert [backoff_delay(n) for n in range(4)] == [0.5, 1.0, 2.0, 4.0]
    assert backoff_delay(10, cap=30.0) == 30.0  # the cap stops unbounded waits

    sleeps: list[float] = []
    state = {"calls": 0}

    def fn() -> str:
        state["calls"] += 1
        if state["calls"] < 4:
            raise TransientError("429")
        return "ok"

    assert call_with_backoff(fn, attempts=5, sleep=sleeps.append) == "ok"
    assert sleeps == [0.5, 1.0, 2.0]  # what we *would* have waited, with zero real delay


# AI Example 433: Jitter with a seeded RNG spreads out retrying clients
def jittered_delay(attempt: int, rng: random.Random, base: float = 0.5, cap: float = 30.0) -> float:
    """'Full jitter': uniform in [0, exponential delay]. Prevents thundering herds."""
    return rng.uniform(0.0, backoff_delay(attempt, base=base, cap=cap))


def test_433_jitter_with_seeded_rng() -> None:
    delays = [jittered_delay(n, random.Random(123)) for n in range(6)]
    again = [jittered_delay(n, random.Random(123)) for n in range(6)]
    assert delays == again  # same seed -> same jitter: reproducible tests
    for attempt in range(6):
        ceiling = backoff_delay(attempt)
        assert 0.0 <= delays[attempt] <= ceiling
    # A single shared rng yields different values per draw (the herd is spread out)
    rng = random.Random(7)
    draws = {jittered_delay(3, rng) for _ in range(5)}
    assert len(draws) == 5


# AI Example 434: Retry only on specific exceptions
def retry_on[**P, R](
    exceptions: tuple[type[Exception], ...], attempts: int
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(fn: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(attempts):
                try:
                    return fn(*args, **kwargs)
                except exceptions:
                    if attempt == attempts - 1:
                        raise
            raise AssertionError("unreachable when attempts >= 1")

        return wrapper

    return decorator


def test_434_retry_only_on_specific_exceptions() -> None:
    calls = {"n": 0}

    @retry_on((TransientError,), attempts=3)
    def bad_request() -> str:
        calls["n"] += 1
        raise ValueError("400: prompt too long")  # retrying a bad request can never help

    with pytest.raises(ValueError):
        bad_request()
    assert calls["n"] == 1  # permanent errors fail fast

    calls["n"] = 0

    @retry_on((TransientError,), attempts=3)
    def always_transient() -> str:
        calls["n"] += 1
        raise TransientError("503")

    with pytest.raises(TransientError):
        always_transient()
    assert calls["n"] == 3


# AI Example 435: A rate-limit exception carries retry_after
class RateLimitError(Exception):
    def __init__(self, retry_after: float) -> None:
        super().__init__(f"rate limited; retry after {retry_after}s")
        self.retry_after = retry_after


def call_honoring_retry_after[R](
    fn: Callable[[], R], attempts: int, sleep: Callable[[float], None], base: float = 0.5
) -> R:
    for attempt in range(attempts):
        try:
            return fn()
        except RateLimitError as exc:
            if attempt == attempts - 1:
                raise
            # Respect the server's hint if it asks for longer than our own backoff
            sleep(max(exc.retry_after, backoff_delay(attempt, base=base)))
    raise AssertionError("unreachable when attempts >= 1")


def test_435_rate_limit_error_retry_after() -> None:
    hints = iter([10.0, 0.1])
    sleeps: list[float] = []

    def fn() -> str:
        try:
            raise RateLimitError(next(hints))
        except StopIteration:
            return "done"

    assert call_honoring_retry_after(fn, attempts=4, sleep=sleeps.append) == "done"
    # attempt 0: max(10.0, 0.5) -> 10.0 ; attempt 1: max(0.1, 1.0) -> 1.0
    assert sleeps == [10.0, 1.0]
    assert RateLimitError(3.0).retry_after == 3.0


# AI Example 436: A circuit breaker state machine with an injected clock
class FakeClock:
    """A controllable clock: tests move time forward explicitly."""

    def __init__(self, start: float = 0.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class CircuitOpenError(Exception):
    pass


class CircuitBreaker:
    def __init__(self, failure_threshold: int, reset_timeout: float, clock: Callable[[], float]) -> None:
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.clock = clock
        self.state = "closed"
        self.failures = 0
        self.opened_at = 0.0

    def call[R](self, fn: Callable[[], R]) -> R:
        if self.state == "open":
            if self.clock() - self.opened_at < self.reset_timeout:
                raise CircuitOpenError("circuit open: skipping call")
            self.state = "half_open"  # allow one trial call
        try:
            result = fn()
        except Exception:
            self.failures += 1
            if self.state == "half_open" or self.failures >= self.failure_threshold:
                self.state = "open"
                self.opened_at = self.clock()
            raise
        self.state = "closed"
        self.failures = 0
        return result


def test_436_circuit_breaker_state_machine() -> None:
    clock = FakeClock()
    breaker = CircuitBreaker(failure_threshold=2, reset_timeout=30.0, clock=clock)
    calls: list[str] = []
    healthy = {"value": False}

    def provider() -> str:
        calls.append("hit")
        if not healthy["value"]:
            raise TransientError("503")
        return "ok"

    for _ in range(2):
        with pytest.raises(TransientError):
            breaker.call(provider)
    assert breaker.state == "open"

    with pytest.raises(CircuitOpenError):
        breaker.call(provider)
    assert len(calls) == 2  # the open circuit shielded the provider

    clock.advance(30.0)  # cool-down elapsed -> half-open trial
    healthy["value"] = True
    assert breaker.call(provider) == "ok"
    assert breaker.state == "closed"
    assert len(calls) == 3

    # A failed half-open trial re-opens immediately
    healthy["value"] = False
    for _ in range(2):
        with pytest.raises(TransientError):
            breaker.call(provider)
    clock.advance(30.0)
    with pytest.raises(TransientError):
        breaker.call(provider)
    assert breaker.state == "open"


# AI Example 437: Timeout via deadline arithmetic with a fake clock
class DeadlineExceeded(Exception):
    pass


def retry_until_deadline[R](
    fn: Callable[[], R], clock: FakeClock, timeout: float, delay: float
) -> R:
    deadline = clock() + timeout
    while True:
        try:
            return fn()
        except TransientError as exc:
            if deadline - clock() <= delay:  # no time left for another wait + attempt
                raise DeadlineExceeded(f"gave up with {deadline - clock():.1f}s left") from exc
            clock.advance(delay)  # stands in for sleep(delay)


def test_437_timeout_via_deadline_arithmetic() -> None:
    clock = FakeClock(start=100.0)
    attempts: list[float] = []

    def always_fails() -> str:
        attempts.append(clock())
        raise TransientError("timeout")

    with pytest.raises(DeadlineExceeded) as exc_info:
        retry_until_deadline(always_fails, clock, timeout=5.0, delay=2.0)
    assert attempts == [100.0, 102.0, 104.0]  # a 4th wait would pass the 105.0 deadline
    assert isinstance(exc_info.value.__cause__, TransientError)

    # Succeeding before the deadline returns normally
    clock2 = FakeClock()
    seen = {"n": 0}

    def recovers() -> str:
        seen["n"] += 1
        if seen["n"] < 3:
            raise TransientError("slow")
        return "ok"

    assert retry_until_deadline(recovers, clock2, timeout=10.0, delay=1.0) == "ok"
    assert clock2() == 2.0


# AI Example 438: A token-bucket rate limiter with a fake clock
class TokenBucket:
    """Allows bursts up to `capacity`, refilling `rate` tokens per second."""

    def __init__(self, capacity: float, rate: float, clock: Callable[[], float]) -> None:
        self.capacity = capacity
        self.rate = rate
        self.clock = clock
        self.tokens = capacity
        self.updated = clock()

    def try_acquire(self, cost: float = 1.0) -> bool:
        now = self.clock()
        self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.rate)
        self.updated = now
        if self.tokens >= cost:
            self.tokens -= cost
            return True
        return False


def test_438_token_bucket_rate_limiter() -> None:
    clock = FakeClock()
    bucket = TokenBucket(capacity=3, rate=1.0, clock=clock)  # 1 request/second, burst of 3
    assert [bucket.try_acquire() for _ in range(4)] == [True, True, True, False]

    clock.advance(2.0)  # refills 2 tokens
    assert bucket.try_acquire() and bucket.try_acquire()
    assert not bucket.try_acquire()

    clock.advance(1000.0)  # refill is capped at capacity, not 1000 tokens
    assert bucket.try_acquire(cost=3)
    assert bucket.tokens == pytest.approx(0.0)
    # Providers meter tokens-per-minute too: use cost=<prompt tokens> for that limit


# AI Example 439: Giving up raises the last error
def test_439_giving_up_raises_last_error() -> None:
    sleeps: list[float] = []
    counter = {"n": 0}

    def fn() -> str:
        counter["n"] += 1
        raise TransientError(f"failure #{counter['n']}")

    with pytest.raises(TransientError, match=r"failure #3"):
        call_with_backoff(fn, attempts=3, sleep=sleeps.append)
    assert counter["n"] == 3
    assert sleeps == [0.5, 1.0]  # no pointless sleep after the final attempt


# AI Example 440: An idempotent call wrapper avoids duplicate side effects on retry
class IdempotentCaller:
    def __init__(self) -> None:
        self._results: dict[str, Any] = {}

    @staticmethod
    def key_for(name: str, payload: dict[str, Any]) -> str:
        blob = json.dumps({"name": name, "payload": payload}, sort_keys=True)
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()

    def call[R](self, name: str, payload: dict[str, Any], fn: Callable[[], R]) -> R:
        key = self.key_for(name, payload)
        if key in self._results:
            return self._results[key]  # replay the stored result, skip the side effect
        result = fn()  # a failure raises here and is NOT cached, so a retry runs again
        self._results[key] = result
        return result


def test_440_idempotent_call_wrapper() -> None:
    caller = IdempotentCaller()
    executed: list[str] = []

    def charge() -> str:
        executed.append("charged")
        return "receipt-1"

    assert caller.call("charge", {"user": 1, "amount": 5}, charge) == "receipt-1"
    # Same logical request (dict order differs) is served from the cache
    assert caller.call("charge", {"amount": 5, "user": 1}, charge) == "receipt-1"
    assert executed == ["charged"]
    # A different payload is a different request
    caller.call("charge", {"user": 2, "amount": 5}, charge)
    assert len(executed) == 2

    # Failures are not remembered, so retrying after an error does execute again
    tries = {"n": 0}

    def flaky() -> str:
        tries["n"] += 1
        if tries["n"] == 1:
            raise TransientError("boom")
        return "fine"

    with pytest.raises(TransientError):
        caller.call("embed", {"id": 9}, flaky)
    assert caller.call("embed", {"id": 9}, flaky) == "fine"
    assert tries["n"] == 2

"""Topic: context managers, datetime arithmetic and asyncio basics.

Examples 141-150. Only fixed dates are used and nothing sleeps for real
(asyncio.sleep(0) merely yields to the event loop).
"""

import asyncio
import contextlib
import io
from collections.abc import AsyncGenerator, Iterator
from contextlib import ExitStack, contextmanager, redirect_stdout, suppress
from datetime import UTC, date, datetime, timedelta, timezone
from types import TracebackType

import pytest


class Recorder:
    """Class-based context manager that logs enter/exit events."""

    def __init__(self, events: list[str], swallow: bool = False) -> None:
        self.events = events
        self.swallow = swallow

    def __enter__(self) -> "Recorder":
        self.events.append("enter")
        return self  # bound by `with ... as r`

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> bool:
        self.events.append(f"exit:{exc_type.__name__ if exc_type else None}")
        return self.swallow  # True suppresses the exception


# Example 141: __enter__/__exit__ define a context manager; returning True from __exit__ swallows errors
def test_141_class_based_context_manager() -> None:
    events: list[str] = []
    with Recorder(events) as rec:
        events.append("body")
    assert rec.events == ["enter", "body", "exit:None"]

    events.clear()
    with pytest.raises(ValueError):
        with Recorder(events):
            raise ValueError("boom")
    assert events == ["enter", "exit:ValueError"]  # __exit__ still ran

    events.clear()
    with Recorder(events, swallow=True):
        raise ValueError("hidden")  # swallowed, so no exception escapes
    assert events == ["enter", "exit:ValueError"]


@contextmanager
def tracked(events: list[str], name: str) -> Iterator[str]:
    events.append(f"open {name}")
    try:
        yield name  # the body of the `with` block runs here
    finally:
        events.append(f"close {name}")  # runs even if the body raises


# Example 142: @contextmanager turns a generator with one yield into a context manager
def test_142_contextmanager_decorator() -> None:
    events: list[str] = []
    with tracked(events, "db") as name:
        events.append(f"using {name}")
    assert events == ["open db", "using db", "close db"]

    events.clear()
    with pytest.raises(RuntimeError):
        with tracked(events, "db"):
            raise RuntimeError("fail")  # re-raised at the yield; finally still runs
    assert events == ["open db", "close db"]


def noisy_report() -> None:
    print("line 1")
    print("line 2")


# Example 143: suppress ignores chosen exceptions; redirect_stdout captures print output
def test_143_suppress_and_redirect_stdout() -> None:
    data: dict[str, int] = {}
    with suppress(KeyError):
        data["missing"] += 1  # KeyError is silently ignored
    assert data == {}

    buffer = io.StringIO()
    with redirect_stdout(buffer):
        noisy_report()
    assert buffer.getvalue() == "line 1\nline 2\n"

    # contextlib.suppress is equivalent to try/except/pass.
    with contextlib.suppress(ZeroDivisionError):
        _ = 1 / 0


def run_with_resources(events: list[str], names: list[str]) -> None:
    with ExitStack() as stack:
        for name in names:  # a dynamic number of context managers
            stack.enter_context(tracked(events, name))
        stack.callback(events.append, "callback")  # runs on exit as well
        events.append("work")


# Example 144: ExitStack manages a dynamic number of context managers and closes them in LIFO order
def test_144_exit_stack() -> None:
    events: list[str] = []
    run_with_resources(events, ["a", "b"])
    assert events == [
        "open a",
        "open b",
        "work",
        "callback",  # callbacks registered later exit first
        "close b",
        "close a",
    ]


FIXED = datetime(2024, 1, 31, 12, 0, tzinfo=UTC)


def add_days(start: datetime, days: int) -> datetime:
    return start + timedelta(days=days)


# Example 145: datetime/timedelta/timezone arithmetic on fixed dates (2024 is a leap year)
def test_145_datetime_arithmetic() -> None:
    assert add_days(FIXED, 30) == datetime(2024, 3, 1, 12, 0, tzinfo=UTC)  # Feb has 29 days
    assert date(2024, 3, 1) - date(2024, 2, 1) == timedelta(days=29)
    assert timedelta(hours=36).total_seconds() == 129_600
    assert timedelta(days=1, hours=2) == timedelta(hours=26)

    # Aware datetimes in different zones compare by the instant they represent.
    tokyo = timezone(timedelta(hours=9))
    local = FIXED.astimezone(tokyo)
    assert local.hour == 21
    assert local == FIXED  # same instant
    assert local.utcoffset() == timedelta(hours=9)

    assert FIXED.isoformat() == "2024-01-31T12:00:00+00:00"
    assert datetime.fromisoformat("2024-01-31T12:00:00+00:00") == FIXED
    assert FIXED.strftime("%Y/%m/%d %H:%M") == "2024/01/31 12:00"
    # Mixing naive and aware datetimes is an error.
    with pytest.raises(TypeError):
        _ = FIXED - datetime(2024, 1, 1)


async def add_async(a: int, b: int) -> int:
    await asyncio.sleep(0)  # yield control to the event loop once
    return a + b


# Example 146: asyncio.run starts an event loop, runs a coroutine, and returns its result
def test_146_asyncio_run() -> None:
    coro = add_async(2, 3)
    assert asyncio.iscoroutine(coro)  # calling an async def does not run it yet
    assert asyncio.run(coro) == 5

    async def main() -> int:
        first = await add_async(1, 1)
        return await add_async(first, 10)

    assert asyncio.run(main()) == 12


async def double(n: int) -> int:
    await asyncio.sleep(0)
    return n * 2


async def maybe_fail(n: int) -> int:
    await asyncio.sleep(0)
    if n == 2:
        raise ValueError("two is bad")
    return n


# Example 147: gather runs awaitables concurrently and returns results in argument order
def test_147_gather() -> None:
    async def main() -> list[int]:
        return list(await asyncio.gather(double(1), double(2), double(3)))

    assert asyncio.run(main()) == [2, 4, 6]

    async def with_errors() -> list[int | BaseException]:
        # return_exceptions=True returns errors as values instead of raising.
        return list(
            await asyncio.gather(maybe_fail(1), maybe_fail(2), return_exceptions=True)
        )

    results = asyncio.run(with_errors())
    assert results[0] == 1
    assert isinstance(results[1], ValueError)


async def wait_forever() -> str:
    await asyncio.Event().wait()  # nothing ever sets this event
    return "unreachable"


async def with_deadline(delay: float) -> str:
    try:
        async with asyncio.timeout(delay):
            return await wait_forever()
    except TimeoutError:
        return "timed out"


# Example 148: asyncio.timeout cancels the body at its deadline and raises TimeoutError
def test_148_asyncio_timeout() -> None:
    # A deadline of 0 has already passed, so the first real suspension is cancelled.
    assert asyncio.run(with_deadline(0)) == "timed out"

    async def fast() -> str:
        async with asyncio.timeout(5):  # generous deadline, never reached
            await asyncio.sleep(0)
            return "done"

    assert asyncio.run(fast()) == "done"


async def countdown(start: int) -> AsyncGenerator[int]:
    for n in range(start, 0, -1):
        await asyncio.sleep(0)
        yield n  # async generators use both await and yield


# Example 149: async generators are consumed with `async for` or async comprehensions
def test_149_async_generator() -> None:
    async def collect() -> list[int]:
        return [n async for n in countdown(3)]

    assert asyncio.run(collect()) == [3, 2, 1]

    async def first_only() -> int:
        agen = countdown(5)
        first = await anext(agen)  # built-in anext for manual stepping
        await agen.aclose()  # close early so cleanup happens inside the loop
        return first

    assert asyncio.run(first_only()) == 5


class AsyncResource:
    """Async context manager: __aenter__/__aexit__ may await."""

    def __init__(self, events: list[str]) -> None:
        self.events = events

    async def __aenter__(self) -> "AsyncResource":
        await asyncio.sleep(0)
        self.events.append("connect")
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await asyncio.sleep(0)
        self.events.append("disconnect")  # returning None means exceptions propagate


# Example 150: `async with` uses __aenter__/__aexit__, which can await during setup and cleanup
def test_150_async_context_manager() -> None:
    events: list[str] = []

    async def main() -> None:
        async with AsyncResource(events) as res:
            res.events.append("query")

    asyncio.run(main())
    assert events == ["connect", "query", "disconnect"]

    events.clear()

    async def failing() -> None:
        async with AsyncResource(events):
            raise KeyError("oops")

    with pytest.raises(KeyError):
        asyncio.run(failing())
    assert events == ["connect", "disconnect"]  # cleanup still ran

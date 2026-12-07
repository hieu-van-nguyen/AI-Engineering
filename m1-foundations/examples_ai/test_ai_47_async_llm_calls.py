"""Async patterns for LLM calls: gather, semaphores, timeouts, TaskGroup, streaming, retries.

AI Examples 461-470.

Run with: pytest m1-foundations/examples_ai/test_ai_47_async_llm_calls.py -q
"""

import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable

import pytest


async def fake_llm(prompt: str) -> str:
    """Fake LLM: yields to the event loop once (like awaiting network) then echoes."""
    await asyncio.sleep(0)
    return f"echo:{prompt}"


# AI Example 461: asyncio.run with an async fake LLM
def test_461_asyncio_run_fake_llm() -> None:
    # asyncio.run creates a loop, runs the coroutine to completion, then closes the loop.
    result = asyncio.run(fake_llm("hi"))
    assert result == "echo:hi"


# AI Example 462: asyncio.gather preserves input order
async def delayed_llm(prompt: str, yields: int) -> str:
    """Finish after `yields` event-loop turns, so different prompts finish at different times."""
    for _ in range(yields):
        await asyncio.sleep(0)
    return prompt


def test_462_gather_preserves_order() -> None:
    finish_order: list[str] = []

    async def tracked(prompt: str, yields: int) -> str:
        out = await delayed_llm(prompt, yields)
        finish_order.append(out)
        return out

    async def main() -> list[str]:
        return await asyncio.gather(tracked("slow", 5), tracked("mid", 3), tracked("fast", 1))

    results = asyncio.run(main())
    assert finish_order == ["fast", "mid", "slow"]  # completion order differs...
    assert results == ["slow", "mid", "fast"]  # ...but results follow argument order


# AI Example 463: Bounded concurrency with Semaphore, measured by a peak counter
class ConcurrencyProbe:
    def __init__(self) -> None:
        self.active = 0
        self.peak = 0

    async def call(self, sem: asyncio.Semaphore, prompt: str) -> str:
        async with sem:  # at most N coroutines get past this line at once
            self.active += 1
            self.peak = max(self.peak, self.active)
            for _ in range(3):
                await asyncio.sleep(0)  # simulate in-flight request
            self.active -= 1
            return prompt


def test_463_semaphore_bounds_concurrency() -> None:
    probe = ConcurrencyProbe()

    async def main(limit: int) -> list[str]:
        sem = asyncio.Semaphore(limit)
        return await asyncio.gather(*(probe.call(sem, f"p{i}") for i in range(10)))

    results = asyncio.run(main(3))
    assert results == [f"p{i}" for i in range(10)]
    assert probe.peak == 3  # saturated the limit but never exceeded it (rate-limit safety)
    assert probe.active == 0


# AI Example 464: asyncio.timeout on a never-finishing coroutine
async def hanging_llm(never: asyncio.Event) -> str:
    await never.wait()  # an Event nobody sets: blocks forever, without sleeping
    return "unreachable"


def test_464_timeout_on_hanging_call() -> None:
    async def main() -> str:
        never = asyncio.Event()
        try:
            async with asyncio.timeout(0.01):  # tiny real deadline; the hang is event-based
                return await hanging_llm(never)
        except TimeoutError:
            return "timed out"

    assert asyncio.run(main()) == "timed out"


# AI Example 465: gather(return_exceptions=True) for partial failures
async def flaky_llm(prompt: str) -> str:
    await asyncio.sleep(0)
    if "bad" in prompt:
        raise ValueError(f"rejected: {prompt}")
    return prompt.upper()


def test_465_gather_return_exceptions() -> None:
    async def main() -> list[str | BaseException]:
        return await asyncio.gather(
            flaky_llm("ok1"), flaky_llm("bad"), flaky_llm("ok2"), return_exceptions=True
        )

    results = asyncio.run(main())
    # One failure does not discard the successes in a batch job
    assert results[0] == "OK1"
    assert results[2] == "OK2"
    assert isinstance(results[1], ValueError)
    assert str(results[1]) == "rejected: bad"


# AI Example 466: TaskGroup and ExceptionGroup
def test_466_taskgroup_exception_group() -> None:
    async def main() -> ExceptionGroup[Exception]:
        try:
            async with asyncio.TaskGroup() as tg:
                tg.create_task(flaky_llm("bad one"))
                tg.create_task(flaky_llm("bad two"))
                tg.create_task(fake_llm("fine"))
        except ExceptionGroup as eg:  # all child failures arrive together in one group
            return eg
        raise AssertionError("expected an ExceptionGroup")

    eg = asyncio.run(main())
    assert all(isinstance(e, ValueError) for e in eg.exceptions)
    matched, rest = eg.split(ValueError)  # what `except* ValueError` does under the hood
    assert rest is None and matched is not None
    assert sorted(str(e) for e in eg.exceptions) == ["rejected: bad one", "rejected: bad two"]

    async def happy() -> list[str]:
        async with asyncio.TaskGroup() as tg:
            t1 = tg.create_task(fake_llm("a"))
            t2 = tg.create_task(fake_llm("b"))
        return [t1.result(), t2.result()]  # all done once the block exits

    assert asyncio.run(happy()) == ["echo:a", "echo:b"]


# AI Example 467: Async generator streaming tokens
async def stream_tokens(text: str) -> AsyncIterator[str]:
    for token in text.split():
        await asyncio.sleep(0)
        yield token


def test_467_async_generator_streaming() -> None:
    async def main() -> tuple[list[str], str]:
        seen: list[str] = []
        async for tok in stream_tokens("the quick brown fox"):
            seen.append(tok)  # a UI would render each token as it arrives
        # Consuming lazily: stop early and close the generator cleanly
        gen = stream_tokens("a b c d")
        first = await anext(gen)
        await gen.aclose()
        return seen, first

    seen, first = asyncio.run(main())
    assert seen == ["the", "quick", "brown", "fox"]
    assert first == "a"


# AI Example 468: Async queue producer/consumer
def test_468_async_queue_producer_consumer() -> None:
    async def producer(q: asyncio.Queue[str | None], items: list[str]) -> None:
        for item in items:
            await q.put(item)
        await q.put(None)  # sentinel: no more work

    async def consumer(q: asyncio.Queue[str | None]) -> list[str]:
        out: list[str] = []
        while (item := await q.get()) is not None:
            out.append(await fake_llm(item))
        return out

    async def main() -> list[str]:
        q: asyncio.Queue[str | None] = asyncio.Queue(maxsize=2)  # bounded -> backpressure
        _, results = await asyncio.gather(producer(q, ["a", "b", "c", "d", "e"]), consumer(q))
        return results

    assert asyncio.run(main()) == [f"echo:{c}" for c in "abcde"]


# AI Example 469: Cancellation propagates into the awaiting coroutine
def test_469_cancellation_propagation() -> None:
    log: list[str] = []

    async def worker(started: asyncio.Event, never: asyncio.Event) -> None:
        try:
            started.set()
            await never.wait()
        except asyncio.CancelledError:
            log.append("cleanup")  # release resources, then re-raise
            raise

    async def main() -> bool:
        started, never = asyncio.Event(), asyncio.Event()
        task = asyncio.create_task(worker(started, never))
        await started.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        return task.cancelled()

    assert asyncio.run(main()) is True
    assert log == ["cleanup"]


# AI Example 470: Async retry with exponential backoff and a fake sleep
async def retry_async[T](
    fn: Callable[[], Awaitable[T]],
    *,
    attempts: int,
    base_delay: float,
    sleep: Callable[[float], Awaitable[None]],
) -> T:
    for attempt in range(attempts):
        try:
            return await fn()
        except ConnectionError:
            if attempt == attempts - 1:
                raise
            await sleep(base_delay * 2**attempt)  # 1s, 2s, 4s... (recorded, not slept)
    raise AssertionError("unreachable")


def test_470_async_retry_with_fake_sleep() -> None:
    delays: list[float] = []
    failures = 3

    async def fake_sleep(seconds: float) -> None:
        delays.append(seconds)
        await asyncio.sleep(0)

    async def rate_limited_then_ok() -> str:
        nonlocal failures
        if failures:
            failures -= 1
            raise ConnectionError("429")
        return "ok"

    result = asyncio.run(retry_async(rate_limited_then_ok, attempts=5, base_delay=1.0, sleep=fake_sleep))
    assert result == "ok"
    assert delays == [1.0, 2.0, 4.0]

    async def always_fails() -> str:
        raise ConnectionError("down")

    delays.clear()
    with pytest.raises(ConnectionError):
        asyncio.run(retry_async(always_fails, attempts=3, base_delay=0.5, sleep=fake_sleep))
    assert delays == [0.5, 1.0]  # no sleep after the final attempt

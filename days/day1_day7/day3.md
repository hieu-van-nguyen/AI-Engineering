# Day 3: Python Async

[Roadmap](../../README.md) · Previous: [Day 2](day2.md) · Next: [Day 4](day4.md)

**Focus:** Python async
**Time box:** ~1.5–2 hrs
**Deliverable:** script that fetches 20 URLs concurrently with a semaphore

## Goal

Understand async I/O, because LLM apps spend most of their time waiting on network calls, and you will fan out many requests.

## Checklist

### 1. Concepts (~20 min)

- [ ] Write 4 lines in `notes/async.md` explaining: concurrency vs parallelism, the event loop, why `await` doesn't block other tasks, when to use threads/processes instead (CPU-bound work).
- [ ] Read the `asyncio` docs sections on coroutines, tasks, and `asyncio.gather`.

### 2. Basics (~25 min)

- [ ] Write `m1-foundations/async_basics.py` with two coroutines that `await asyncio.sleep(1)`.
- [ ] Run them sequentially, then with `asyncio.gather`; print total times (about 2s vs about 1s).
- [ ] Add a timeout with `asyncio.timeout(...)` (or `asyncio.wait_for` on older versions) and show it cancelling a slow task.

### 3. HTTP with httpx (~25 min)

- [ ] Use `httpx.AsyncClient` as an async context manager (`async with`).
- [ ] Fetch one URL and print status code and elapsed time.
- [ ] Use a public test endpoint or a local server (`python -m http.server`) so you don't hammer anyone's site.
- [ ] Set explicit timeouts: `httpx.Timeout(10.0)`.

### 4. Main deliverable: 20 URLs with a semaphore (~35 min)

- [ ] Create `m1-foundations/fetch_many.py`.
- [ ] Build a list of 20 URLs (e.g., repeat a public test endpoint with different query strings, or use a local server).
- [ ] Use `asyncio.Semaphore(5)` to cap concurrency at 5.
- [ ] Use `asyncio.gather(..., return_exceptions=True)` so one failure doesn't kill the batch.
- [ ] Print a summary: successes, failures, total time, and average per-request time.
- [ ] Run with semaphore limits of 1, 5, and 20; record the three total times in `notes/async.md`.

### 5. Wrap-up (~10 min)

- [ ] Add simple retry (2 attempts with small delay) for failed requests.
- [ ] Journal entry for the day.

## Definition of Done

- [ ] `fetch_many.py` fetches 20 URLs, never exceeds the semaphore limit, and reports failures without crashing.
- [ ] Timing comparison (limit 1 vs 5 vs 20) recorded in `notes/async.md`.
- [ ] You can explain in one sentence why the semaphore matters for LLM provider rate limits.

## Gotchas

- Don't call `time.sleep()` or blocking `requests` inside a coroutine; it stalls the whole event loop.
- Don't create a new `AsyncClient` per request; reuse one.

Next: [Day 4: NumPy](day4.md)

# Day 14: Review

[Roadmap](../../README.md) · Previous: [Day 13](day13.md) · Next: [Day 15](../day15_day21/day15.md)

**Focus:** Review
**Time box:** ~1.5–2 hrs
**Deliverable:** `notes/week2.md`, passing tests

## Goal

Lock in Week 2: refactor the client, test it without real API calls, and consolidate what you learned about LLM behavior.

## Checklist

### 1. Clean up `llm_client.py` (~30 min)

- [ ] Remove duplicated code between `complete` and `stream`.
- [ ] Add type hints and docstrings; run `uv run mypy m1-foundations/llm_client.py`.
- [ ] Make sure config (model names, timeouts, retries) is not hardcoded in logic.
- [ ] Run `uv run ruff check . && uv run ruff format .`.

### 2. Tests with mocked responses (~45 min)

Create `m1-foundations/tests/test_llm_client.py`. No test may call a real API.

- [ ] Success path: mocked response returns text and token usage; assert the result fields.
- [ ] Retry path: first two calls raise a 429-like error, the third succeeds; assert 3 attempts and that backoff sleep was called (patch `time.sleep` / `asyncio.sleep` so tests are fast).
- [ ] Non-retryable path: 400-like error raises immediately with 1 attempt.
- [ ] Timeout path: a timeout error is retried, then raises `LLMTimeoutError` after max retries.
- [ ] Streaming path: mocked stream yields chunks; assert joined text and that an interruption returns partial text with a flag.
- [ ] Run `uv run pytest -q` and, optionally, `uv run pytest --cov=m1-foundations`.

### 3. Consolidate notes (~25 min)

Create `notes/week2.md` with:

- [ ] What I built (Days 8–13 in one line each).
- [ ] 5 key learnings (e.g., token cost differences, what temperature does, when CoT helps).
- [ ] Results summary: best prompt variant (Day 11), CoT conclusion (Day 12), streaming TTFT numbers (Day 13).
- [ ] 5 things that surprised you.
- [ ] Open questions / things to revisit.

### 4. Self-check (~10 min)

Without looking at notes, can you:

- [ ] Explain tokens, context windows, and sampling parameters?
- [ ] Call two different provider APIs and read usage data?
- [ ] Estimate the cost of a request from token counts?
- [ ] Write a prompt with role, delimiters, and few-shot examples, and measure it against a test set?
- [ ] Explain which errors to retry and why?

Add a catch-up block to Week 3 for anything you can't do.

### 5. Plan Week 3 and commit (~10 min)

- [ ] Skim Days 15–21 in the [roadmap](../../README.md) (structured output, tool calling, testing).
- [ ] Tick Days 8–14 in `notes/progress.md`.
- [ ] `git status`; confirm no `.env` or keys are staged; commit (e.g., `docs: complete week 2`).

## Definition of Done

- [ ] `llm_client.py` is clean, typed, and linted.
- [ ] Tests for success, retry, non-retryable, timeout, and streaming pass with no network access.
- [ ] `notes/week2.md` written.
- [ ] Days 8–14 ticked in your tracker.

Next: [Day 15: Structured output](../day15_day21/day15.md)

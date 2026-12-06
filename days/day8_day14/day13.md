# Day 13: Streaming & Errors

[Roadmap](../../README.md) · Previous: [Day 12](day12.md) · Next: [Day 14](day14.md)

**Focus:** Streaming & errors
**Time box:** ~1.5–2 hrs
**Deliverable:** resilient `llm_client.py` wrapper with retry + timeout

## Goal

Build the small client wrapper every later project will reuse: streaming, timeouts, and safe retries.

## Checklist

### 1. Concepts (~20 min)

- [ ] Read the provider docs on streaming (server-sent events) and on rate limits and error codes (check current docs).
- [ ] Write in `notes/reliability.md`: which errors are retryable (429, 5xx, timeouts, connection errors) and which are not (400, 401, 403, 404).
- [ ] Define exponential backoff with jitter in 2 sentences, and note why jitter matters. Check whether the SDK already retries (many do) so you don't double-retry.

### 2. Streaming (~30 min)

- [ ] Using one provider's SDK, stream a long response and print tokens as they arrive.
- [ ] Measure time to first token (TTFT) and total time; print both.
- [ ] Collect the streamed chunks into the final text and also capture final usage data if the API provides it.
- [ ] Handle a stream interrupted midway (catch the exception, return partial text with a flag).

### 3. Build `llm_client.py` (~45 min)

Create `m1-foundations/llm_client.py`:

- [ ] A small `LLMClient` class (or functions) with `complete(prompt, system=None, ...)` and `stream(...)`.
- [ ] Config via a dataclass or pydantic model: model, max_tokens, temperature, timeout, max_retries.
- [ ] Explicit request timeout (connect and read).
- [ ] Retry with exponential backoff + jitter on retryable errors only; honor the `Retry-After` header when present.
- [ ] Do not retry non-retryable errors; raise clear custom exceptions (`LLMRateLimitError`, `LLMTimeoutError`, `LLMBadRequestError`).
- [ ] Log each attempt (attempt number, error type, delay) using `logging`; never log API keys or full sensitive prompts.
- [ ] Return a typed result object: text, input/output tokens, latency, attempts.

### 4. Try it (~15 min)

- [ ] Simulate failures without spending money: write a fake transport/mock that returns 429 twice and then succeeds.
- [ ] Set a tiny timeout (e.g., 0.001 s) and confirm a clean timeout error.
- [ ] Send an intentionally invalid request (e.g., huge `max_tokens` or an empty message list) and confirm it is not retried.

### 5. Wrap-up (~10 min)

- [ ] Add a short usage example in the module docstring.
- [ ] Journal entry.

## Definition of Done

- [ ] `llm_client.py` supports normal and streaming calls.
- [ ] Retries with backoff and jitter work for 429/5xx/timeouts, and do not happen for 4xx client errors.
- [ ] Timeouts configured and tested.
- [ ] You measured TTFT and total time for one streamed call.

## Gotchas

- Retrying non-idempotent requests can cost you money twice, so keep retries small (2–3).
- Don't retry forever; always set a maximum total time.

Next: [Day 14: Review](day14.md)

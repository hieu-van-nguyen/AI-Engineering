# Day 27: API Wrapper

[Roadmap](../../README.md) · Previous: [Day 26](day26.md) · Next: [Day 28](day28.md)

**Focus:** API wrapper
**Time box:** ~1.5–2 hrs
**Deliverable:** `POST /triage` running locally

## Goal

Expose the pipeline as a FastAPI endpoint with request validation, logging, and sane error handling.

## Checklist

### 1. Setup (~10 min)

- [ ] `uv add fastapi "uvicorn[standard]"` (and `httpx` is already installed for tests).
- [ ] Create `m1-foundations/project1/api.py` and a `settings.py` that reads config (model name, prompt version, timeouts, max ticket length) from environment variables.

### 2. Define the contract (~20 min)

- [ ] Request model: `subject` (max length), `body` (max length), optional `ticket_id`. Reject empty bodies and oversized input with a 422 and a clear message.
- [ ] Response model: the triage fields plus `request_id`, `prompt_version`, `latency_ms`, and `usage` (token counts).
- [ ] Error model: consistent JSON body `{ "error": { "code": ..., "message": ..., "request_id": ... } }`.
- [ ] Add examples to the request and response models so `/docs` is useful.

### 3. Implement endpoints (~40 min)

- [ ] `POST /triage`: call `triage_ticket`; return the typed result.
- [ ] `GET /health`: returns `{"status": "ok"}` without calling the model.
- [ ] Use `async def` and your async client; set an overall request timeout.
- [ ] Map failures: validation → 422; provider timeout → 504; provider rate-limit or outage after retries → 503 with `Retry-After` if known; unexpected → 500 with no stack trace in the response.
- [ ] Add a middleware that creates a request ID, adds it to the response header, and logs one structured line per request: request ID, route, status, latency, tokens, prompt version. **Never log ticket bodies or API keys.**
- [ ] Fail startup with a clear message if the API key is missing.

### 4. Test it (~30 min)

- [ ] Run: `uv run uvicorn m1-foundations.project1.api:app --reload` (adjust the module path to your layout).
- [ ] Try with curl or the `/docs` page: a normal ticket, an empty body, an oversized body, and an injection ticket.
- [ ] Write offline tests with FastAPI's `TestClient` and the `FakeLLM` injected (use dependency overrides): success, 422 validation, 503 on simulated provider outage, `/health`.
- [ ] `uv run pytest -q` passes.

### 5. Wrap-up (~10 min)

- [ ] Document the endpoints and a curl example in `m1-foundations/project1/README.md`.
- [ ] Journal entry.

## Definition of Done

- [ ] `POST /triage` returns validated typed JSON locally; `/health` works.
- [ ] Input validation and error mapping behave as listed.
- [ ] Structured logs with request IDs, and no sensitive content logged.
- [ ] Offline API tests pass.

## Gotchas

- Run the service bound to `127.0.0.1` locally; don't expose it without authentication.
- Never return raw provider error messages to callers; they can leak internals.

Next: [Day 28: Dockerize + CI](day28.md)

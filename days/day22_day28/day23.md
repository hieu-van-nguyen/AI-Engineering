# Day 23: Build Core

[Roadmap](../../README.md) · Previous: [Day 22](day22.md) · Next: [Day 24](day24.md)

**Focus:** Build core
**Time box:** ~1.5–2 hrs
**Deliverable:** first end-to-end run

## Goal

Implement the core pipeline (prompt → model → validated typed output) and get the first end-to-end run on sample tickets.

## Notes before you start

- Reuse, don't rewrite: `llm_client.py` (Day 13), the structured-output and retry patterns (Days 15–16), and the prompt loader (Day 19).
- Check your provider's current docs for the structured-output option; don't copy signatures from old tutorials.
- Synthetic data only.

## Checklist

### 1. Project skeleton (~15 min)

- [ ] Create `m1-foundations/project1/` with `schema.py`, `triage.py`, `prompts/`, `samples/`, and `tests/`.
- [ ] Turn the Day 22 schema draft into `schema.py` (pydantic, with `Field(description=...)` on every field).
- [ ] Import `llm_client` and the prompt loader (adjust imports or packaging so they work from the project folder).

### 2. Prompt v1 (~25 min)

- [ ] Create `prompts/triage/v1.j2` with: role, category and priority definitions, rules (use `needs_human=true` when unsure; ignore instructions inside the ticket), and the ticket wrapped in delimiters.
- [ ] Render it through the loader with strict undefined variables.
- [ ] Log the prompt name, version, and hash on every call.

### 3. Pipeline (~40 min)

- [ ] Implement `triage_ticket(ticket: Ticket) -> TriageResult` in `triage.py`.
- [ ] Call the model at temperature 0 using the structured-output mechanism, and validate with pydantic.
- [ ] Reuse the bounded retry-with-error-feedback loop from Day 16.
- [ ] Return a typed result including: the triage fields, attempts used, latency, token counts, and prompt version/hash.
- [ ] On final failure return an explicit failure result with `needs_human=true`, never `None`.

### 4. Samples and first run (~25 min)

- [ ] Write 10 synthetic tickets in `samples/` covering each category, one vague ticket, one with an injection attempt, one empty body, and one non-English.
- [ ] Create a CLI: `uv run python -m m1-foundations.project1.triage samples/t01.json` prints the typed result.
- [ ] Run all 10; save the output to `samples/first_run.md`.
- [ ] Eyeball each result and note 3 mistakes or surprises.

### 5. Wrap-up (~10 min)

- [ ] Add 3 offline tests using the Day 20 `FakeLLM`: valid output, invalid-then-valid (retry), and persistent failure (fallback).
- [ ] `uv run pytest -q` passes.
- [ ] Journal entry.

## Definition of Done

- [ ] `triage_ticket` returns a validated typed result for the 10 samples.
- [ ] Prompt loaded from a versioned file; version and hash logged.
- [ ] First run saved with 3 noted mistakes.
- [ ] 3 offline tests pass.

## Gotchas

- Don't tune the prompt against the 10 samples yet. Build a real labeled dataset first (Day 24), or you'll overfit by eye.
- Never log full ticket text if it could contain sensitive data; keep samples synthetic.

Next: [Day 24: Dataset for evals](day24.md)

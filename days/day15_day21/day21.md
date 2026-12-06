# Day 21: Review

[Roadmap](../../README.md) · Previous: [Day 20](day20.md) · Next: [Day 22](../day22_day28/day22.md)

**Focus:** Review
**Time box:** ~1–2 hrs (light day)
**Deliverable:** `notes/week3.md`

## Goal

Consolidate Week 3 (structured output, tool calling, prompt management, testing) and get ready to build Project 1 with evals in Week 4.

## Checklist

### 1. Refactor (~35 min)

- [ ] Remove duplication between the extractor and tool assistant (shared client, prompt loading, logging).
- [ ] Make sure config (models, timeouts, caps, paths) lives in one place, not scattered constants.
- [ ] Run `uv run ruff check . && uv run ruff format .` and `uv run mypy m1-foundations`.
- [ ] Run `uv run pytest -q`; everything passes.
- [ ] Check for secrets: `git status`, `git diff --stat`, and confirm `.env` is not tracked.

### 2. Consolidate notes (~30 min)

Create `notes/week3.md` with:

- [ ] What I built (Days 15–20 in one line each).
- [ ] Key learnings (top 5): e.g., structured output vs validation, retry-with-feedback effects, tool descriptions matter, prompts as versioned artifacts, mocks vs evals.
- [ ] Metrics snapshot: first-try validation rate and retry rate (Day 16), test coverage (Day 20).
- [ ] **5 things that surprised you.**
- [ ] Open questions / things to revisit.
- [ ] Merge the four small notes (`structured-output.md`, `tool-calling.md`, `prompt-management.md`, `testing-llm-code.md`) into an index list at the top of `notes/week3.md`.

### 3. Self-check (~15 min)

Without looking at code, can you:

- [ ] Define a pydantic schema and explain valid JSON vs schema-valid vs correct?
- [ ] Write a bounded retry loop that feeds validation errors back?
- [ ] Draw the tool-calling message sequence and explain why args need validation?
- [ ] Explain direct vs indirect prompt injection and two mitigations?
- [ ] Test an LLM app offline with a fake model, and say what mocks can't prove?

Add a catch-up block to Week 4 for anything you can't do.

### 4. Prepare Week 4 (~15 min)

- [ ] Read Days 22–30 in the [roadmap](../../README.md) (Project 1: spec, eval set, harness, API, Docker/CI, demo).
- [ ] Pick your Project 1 idea now (e.g., support ticket triage or PR summarizer) so Day 22 can start immediately; jot 3 candidate ideas in `notes/week3.md` with one line on why each is evaluable (clear right/wrong labels).
- [ ] Confirm you can create realistic synthetic data for it (no confidential data).
- [ ] Tick Days 15–21 in `notes/progress.md`; `git status` and commit if you want (e.g., `docs: complete week 3`).

## Definition of Done

- [ ] Code is refactored, linted, typed, and all tests pass.
- [ ] `notes/week3.md` is written with 5 surprises and a metrics snapshot.
- [ ] Project 1 idea chosen (or shortlisted).
- [ ] Days 15–21 ticked in your tracker.

Next: [Day 22: Project design](../day22_day28/day22.md)

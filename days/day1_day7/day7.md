# Day 7: Review

[Roadmap](../../README.md) · Previous: [Day 6](day6.md) · Next: [Day 8](../day8_day14/day8.md)

**Focus:** Review
**Time box:** ~1–1.5 hrs (light day)
**Deliverable:** `notes/week1.md`, plan week 2

## Goal

Consolidate Week 1, close loose ends, and prepare Week 2 so Day 8 starts instantly.

## Checklist

### 1. Re-read and tidy (~20 min)

- [ ] Re-read your 6 journal entries (`journal/`). Highlight blockers, surprises, and anything unfinished.
- [ ] Finish or explicitly defer unfinished items (write them in `notes/week1.md` under "Deferred").
- [ ] Run everything one last time: `uv run pytest -q`, `uv run ruff check .`, `uv run mypy m1-foundations`.
- [ ] Make sure no secrets are tracked: `git status`, `git diff --stat`, and `git grep -n "sk-"` returns nothing.

### 2. Flashcards (~25 min)

Write 10 flashcards (Q → A) in `notes/week1.md`. Suggested topics (adjust to what you found hard):

- [ ] Dataclass vs pydantic model
- [ ] What does `ValidationError` give you?
- [ ] Concurrency vs parallelism
- [ ] What does a semaphore do, and why for LLM APIs?
- [ ] Broadcasting rule
- [ ] Why vectorize?
- [ ] Cosine similarity formula and range
- [ ] `loc` vs `iloc`
- [ ] `merge` how= options
- [ ] Why `.env` is not committed

Quiz yourself without looking; mark the cards you missed and re-read those topics.

### 3. Self-check (~15 min)

Without looking at code, can you do each of these? Tick honestly.

- [ ] Write a typed pydantic model and validate bad input.
- [ ] Fetch many URLs concurrently with a cap.
- [ ] Compute cosine similarity between two vectors using only vector ops.
- [ ] Clean and aggregate a DataFrame.
- [ ] Run tests and a type checker.

If you can't, add a 30-minute catch-up block to Week 2's schedule.

### 4. Plan Week 2 (~20 min)

- [ ] Skim Days 8–14 in the [roadmap](../../README.md).
- [ ] Confirm API keys work and billing/spend limits are set (Days 9–13 make real API calls).
- [ ] Block calendar time for each day this week.
- [ ] Write the top 3 goals for Week 2 in `notes/week1.md` under "Next week".

### 5. Commit and track (~10 min)

- [ ] Tick Days 1–7 in `notes/progress.md`.
- [ ] Review `git status`, then commit (message e.g. `docs: complete week 1 notes and code`).
- [ ] Optional: push to your remote.

## `notes/week1.md` Template

```markdown
# Week 1 Review
## What I built
## What I learned (top 5)
## What was hard
## Deferred / unfinished
## Flashcards (10)
## Next week: top 3 goals
```

## Definition of Done

- [ ] `notes/week1.md` exists with 10 flashcards and the Week 2 plan.
- [ ] All Week 1 code runs; tests, lint, and type checks pass.
- [ ] No secrets in Git history.
- [ ] Days 1–7 ticked in your progress tracker.

Next: [Day 8: How LLMs work](../day8_day14/day8.md)

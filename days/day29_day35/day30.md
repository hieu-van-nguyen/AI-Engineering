# Day 30: Milestone 1

[Roadmap](../../README.md) · Previous: [Day 29](day29.md) · Next: [Day 31](day31.md)

**Focus:** Milestone 1
**Time box:** ~2–3 hrs
**Deliverable:** published post + `notes/month1-retro.md`

## Goal

Close Month 1: publish a short write-up of what you learned building your first LLM app, and honestly assess yourself against the month's goals.

## Notes before you start

- Publish only what is allowed: no confidential data, internal system names, or real customer examples. Use your company's review process for external posts, or publish internally.
- Use your own project, synthetic data, and measured numbers.

## Checklist

### 1. Self-assess against Month 1 goals (~40 min)

- [ ] Re-read the Month 1 goal in the [roadmap](../../README.md): fluent Python AI toolchain, tested LLM app with structured output and tool calling.
- [ ] In `notes/month1-retro.md`, rate yourself 1–5 with one line of evidence for each:
  - [ ] Typed Python, pydantic, async
  - [ ] NumPy/pandas basics
  - [ ] LLM API usage (tokens, streaming, retries)
  - [ ] Prompting and measuring prompts
  - [ ] Structured output and failure handling
  - [ ] Tool calling
  - [ ] Offline testing of LLM code
  - [ ] Building evals and iterating with them
  - [ ] Packaging (API, Docker, CI)
- [ ] Count actual days completed and hours spent versus plan.

### 2. Retrospective (~30 min)

- [ ] What worked (top 3), what didn't (top 3), what you'd change in how you study.
- [ ] Your 3 biggest surprises about LLM behavior.
- [ ] Skills to revisit during Month 2 (limit to 3, with a plan).
- [ ] Adjust the pace for Month 2 if needed: edit assumptions in the README only if you are really changing the plan.

### 3. Write the post (~60 min)

Title idea: "What I learned building my first LLM app".

- [ ] Outline: the problem, the build in 3–4 steps, the eval results (a table), one thing that failed, 3 lessons.
- [ ] Draft about 600–900 words with 1 diagram or table and a link to the project repo or README.
- [ ] Include real numbers (baseline vs best, cost per 1,000 tickets with the date).
- [ ] Ask one colleague to read it and give feedback; revise.
- [ ] Remove anything confidential; check links.

### 4. Publish and archive (~15 min)

- [ ] Publish (internal wiki, blog, or LinkedIn per your policy).
- [ ] Save the link and a copy in `notes/month1-retro.md`.
- [ ] Tidy the repo: ensure `m1-foundations/` has a top-level README pointing to each project and notebook.
- [ ] Commit your work (`git status` first; confirm `.env` isn't staged).

### 5. Plan Month 2 (~15 min)

- [ ] Skim Days 31–60 in the [roadmap](../../README.md) (math, classical ML, neural nets, transformers).
- [ ] Block time for Day 31, and pick 2 resources (e.g., 3Blue1Brown *Essence of Linear Algebra*, Karpathy *Neural Networks: Zero to Hero*).
- [ ] Tick Days 1–30 in `notes/progress.md`.

## Definition of Done

- [ ] `notes/month1-retro.md` has ratings with evidence, retro, and the post link.
- [ ] Post published (or submitted for review) with real measurements.
- [ ] Month 2 plan and first resources chosen.

## Gotchas

- Don't skip this day because it isn't "coding". Writing exposes what you don't actually understand.
- Perfectionism kills posts. Ship a good short one.

Next: [Day 31: Linear algebra](day31.md)

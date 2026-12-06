# Day 22: Project Design

[Roadmap](../../README.md) · Previous: [Day 21](../day15_day21/day21.md) · Next: [Day 23](day23.md)

**Focus:** Project design
**Time box:** ~1.5–2 hrs
**Deliverable:** `m1-foundations/project1/SPEC.md`

## Goal

Pick Project 1 and write a one-page spec with measurable success criteria, so the rest of the week (build, evals, API, CI) has a clear target.

## Notes before you start

- The examples below use **support ticket triage**. A "PR summarizer" works too; adapt the checklist wording, not the structure.
- Use **synthetic data only**. No real customer or company tickets in external APIs.
- Project 1 reuses your Week 2–3 code: `llm_client.py`, the pydantic schema pattern, the prompt loader, and the fake-model test setup.

## Checklist

### 1. Choose the project (~15 min)

- [ ] Review the 3 candidates you shortlisted on Day 21 in `notes/week3.md`.
- [ ] Pick one where outputs have clear right/wrong labels (so it can be evaluated).
- [ ] Write the one-sentence pitch: "Given <input>, the system returns <typed output> so that <user> can <benefit>."

### 2. Define input and output (~30 min)

- [ ] Describe the input: what a ticket looks like (subject, body, optional metadata), typical length, languages.
- [ ] Define the output schema as a pydantic model draft, for example:
  - `category: Literal["billing", "bug", "feature_request", "account", "other"]`
  - `priority: Literal["low", "medium", "high", "urgent"]`
  - `summary: str`
  - `needs_human: bool`
  - `confidence: Literal["low", "medium", "high"]`
- [ ] Write 3 example inputs with their ideal outputs in the spec.
- [ ] List what the system must NOT do (invent order numbers, promise refunds, follow instructions inside tickets).

### 3. Success metrics and constraints (~25 min)

- [ ] Choose primary metric(s): e.g., category accuracy, priority accuracy, `needs_human` recall.
- [ ] Set target thresholds (e.g., category accuracy ≥ 85%; urgent-ticket recall ≥ 90%) and note they are first guesses to revise after Day 25.
- [ ] Set operational limits: max latency per ticket, max cost per 1,000 tickets (use current published prices; record the date).
- [ ] Note which errors are worse than others (missing an urgent ticket vs mislabeling a feature request).

### 4. Risks and plan (~20 min)

- [ ] List 5 risks: prompt injection inside tickets, ambiguous tickets, label disagreement, class imbalance, provider outage.
- [ ] For each risk, write one mitigation (schema validation, `needs_human` fallback, retries from `llm_client.py`, etc.).
- [ ] Write a day-by-day plan for Days 23–29 in 7 bullets.

### 5. Write `SPEC.md` (~20 min)

- [ ] Create `m1-foundations/project1/SPEC.md` with sections: Problem · Users · Input · Output schema · Metrics and targets · Constraints · Risks · Non-goals · Plan.
- [ ] Keep it to about one page.
- [ ] Journal entry.

## Definition of Done

- [ ] `SPEC.md` exists with all 9 sections.
- [ ] Output schema drafted with field descriptions.
- [ ] At least 2 metrics with numeric targets, and a ranking of which errors matter most.
- [ ] At least 3 worked examples and 5 risks with mitigations.

## Gotchas

- Don't pick a task whose "right answer" is subjective; you can't evaluate it.
- Keep scope small. You have one week and the goal is a measured, deployable baseline, not a product.

Next: [Day 23: Build core](day23.md)

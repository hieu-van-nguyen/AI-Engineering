# Day 84: Hallucination control

[Roadmap](../../README.md) · Previous: [Day 83](day83.md) · Next: [Day 85](../day85_day91/day85.md)

**Focus:** Hallucination control
**Time box:** ~1.5–2 hrs
**Deliverable:** measured drop in unsupported answers

## Goal

Reduce unsupported answers by making "I don't know" and citation enforcement reliable.

## Checklist

### Baseline (~25 min)

- [ ] Using your eval set's unanswerable questions plus 20 more you write, measure the unsupported-answer rate (answers asserting facts not in context) and the false-refusal rate on answerable questions.

### Mitigations (~55 min)

Add one at a time and measure after each:

- [ ] Stronger prompt rules and examples of correct refusals.
- [ ] A retrieval-score threshold: refuse or ask a clarifying question when top scores are low.
- [ ] Citation validation: every claim must cite a retrieved passage; reject outputs with invalid citations.
- [ ] A second-pass groundedness check with a cheap judge model, with retry or refusal on failure.

### Report (~30 min)

- [ ] Table: each mitigation vs unsupported-answer rate, false-refusal rate, latency, and cost.
- [ ] Choose the final combination and write the trade-off between safety and helpfulness.

## Definition of Done

- [ ] Measured drop in unsupported answers with each mitigation's effect and cost.
- [ ] Final configuration chosen with the false-refusal rate stated.

## Gotchas

- Over-refusal also fails users; track both rates.

Next: [Day 85: Advanced patterns](../day85_day91/day85.md)

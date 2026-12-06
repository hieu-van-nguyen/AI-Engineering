# Day 58: When to fine-tune

[Roadmap](../../README.md) · Previous: [Day 57](day57.md) · Next: [Day 59](day59.md)

**Focus:** When to fine-tune
**Time box:** ~1.5–2 hrs
**Deliverable:** `notes/prompt-vs-rag-vs-finetune.md`

## Goal

Build a decision framework for choosing prompting, RAG, or fine-tuning, and test it on real scenarios.

## Checklist

### Frame the options (~30 min)

- [ ] In `notes/prompt-vs-rag-vs-finetune.md`, write for each option: what problem it solves, data needed, cost to build and run, latency, maintenance, and typical failure modes.
- [ ] Add a fourth option: "do nothing or use a rules/search solution".

### Decision flow (~30 min)

- [ ] Draw a decision tree with questions such as: Is the knowledge changing or private? Do outputs need citations? Is the issue style/format vs facts? How much labeled data exists? What are latency and cost limits?
- [ ] Add rules: start with prompting plus evals, add RAG for knowledge, fine-tune for style, format, or cost reduction at scale.

### Apply it (~30 min)

- [ ] Evaluate 6 scenarios (for example support bot over docs, JSON extraction, tone rewriting, code review assistant, medical Q&A, high-volume classification) and write the recommendation, evidence needed, and a rough cost estimate each.
- [ ] Apply it to your Project 1: what would you change if volume were 100× higher?

### Review (~10 min)

- [ ] Ask a colleague to challenge two of your recommendations; record the discussion.

## Definition of Done

- [ ] Decision tree and per-option comparison exist.
- [ ] Six scenarios analyzed with recommendations and costs.
- [ ] Project 1 analysis written.

## Gotchas

- Fine-tuning is often adopted too early; require an eval showing prompting plus RAG is insufficient first.

Next: [Day 59: Cleanup + write-up](day59.md)

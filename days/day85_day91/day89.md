# Day 89: Docs & demo

[Roadmap](../../README.md) · Previous: [Day 88](day88.md) · Next: [Day 90](day90.md)

**Focus:** Docs & demo
**Time box:** ~2 hrs
**Deliverable:** polished `m3-rag/`

## Goal

Package the RAG project so others can understand, run, and trust it.

## Checklist

### README (~50 min)

- [ ] Write `m3-rag/README.md`: problem, users, architecture diagram, quickstart (setup, ingest, run API/UI, run evals), configuration, security notes, and limitations.
- [ ] Add the results table: baseline vs each improvement on recall@5, MRR, faithfulness, unsupported-answer rate, latency, and cost.

### Demo (~40 min)

- [ ] Script a 3-minute demo: ask a good question, show citations, ask an unanswerable question, show the eval report and the CI check.
- [ ] Record, check for private data, and link it from the README (no large binaries in Git).

### Verify (~30 min)

- [ ] Fresh clone, follow the quickstart exactly, and fix gaps.
- [ ] Check links, run lint and tests, and remove stray files.

## Definition of Done

- [ ] README with architecture, quickstart, results, and limits.
- [ ] 3-minute demo recorded and linked.
- [ ] Fresh-clone run succeeds.

## Gotchas

- Report negative results honestly; they are the most useful part of a case study.

Next: [Day 90: Milestone 3](day90.md)

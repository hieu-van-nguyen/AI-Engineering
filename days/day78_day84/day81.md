# Day 81: Review

[Roadmap](../../README.md) · Previous: [Day 80](day80.md) · Next: [Day 82](day82.md)

**Focus:** Review
**Time box:** ~1–2 hrs (review day)
**Deliverable:** `notes/retrieval-experiments.md` with recommended config

## Goal

Compare all retrieval variants side by side and choose a configuration with evidence.

## Checklist

### Consolidate (~40 min)

- [ ] Build a single table in `notes/retrieval-experiments.md`: dense, BM25, hybrid, +rerank, +query transforms; with recall@5, MRR, nDCG, p95 latency, cost per 1,000 queries.
- [ ] Re-run the best configuration on the hold-out questions to check for overfitting.

### Decide (~25 min)

- [ ] Write the recommended configuration (chunker, size, enrichment, retriever, reranker, k) and the reason, including when you would choose a cheaper variant.
- [ ] List the next three things to try if recall is still low.

### Wrap-up (~25 min)

- [ ] Flashcards (10) and an update of `notes/week11.md`; run tests and lint.
- [ ] Skim Days 82–90; tick Days 75–81 in `notes/progress.md`; commit.

## Definition of Done

- [ ] Side-by-side comparison table with hold-out check.
- [ ] Recommended configuration written with rationale.

## Gotchas

- If the best variant barely beats the baseline on the hold-out, prefer the simpler one.

Next: [Day 82: Generation eval](day82.md)

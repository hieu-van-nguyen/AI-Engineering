# Day 79: Reranking

[Roadmap](../../README.md) · Previous: [Day 78](day78.md) · Next: [Day 80](day80.md)

**Focus:** Reranking
**Time box:** ~1.5–2 hrs
**Deliverable:** top-5 → before/after metrics and latency cost

## Goal

Add a reranker and measure the quality gain against its latency and cost.

## Checklist

### Concepts (~20 min)

- [ ] In `notes/reranking.md`, explain bi-encoders vs cross-encoders, why reranking the top 50 down to the top 5 is affordable, and when an LLM can serve as a reranker.

### Implement (~55 min)

- [ ] Add a reranking step using a cross-encoder from `sentence-transformers` (check its license) or a hosted rerank API via your approved gateway.
- [ ] Retrieve the top 50 with hybrid search, rerank, then keep the top 5; make the candidate count configurable.
- [ ] Cache rerank results for repeated query/chunk pairs in tests.

### Measure (~35 min)

- [ ] Compare before/after reranking on recall@5, MRR, and nDCG@10; sweep candidates 20/50/100.
- [ ] Record added p50/p95 latency and cost per 1,000 queries.
- [ ] Inspect 5 cases where reranking helped and 3 where it hurt.
- [ ] Add the result to `experiments.md` with a recommendation.

## Definition of Done

- [ ] Rerank stage works with a configurable candidate count and tests.
- [ ] Before/after metrics with latency and cost.

## Gotchas

- Rerankers have input length limits; truncate chunks consistently and test it.

Next: [Day 80: Query transformation](day80.md)

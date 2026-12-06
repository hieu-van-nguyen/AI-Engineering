# Day 78: Hybrid search

[Roadmap](../../README.md) · Previous: [Day 77](../day71_day77/day77.md) · Next: [Day 79](day79.md)

**Focus:** Hybrid search
**Time box:** ~1.5–2 hrs
**Deliverable:** measured improvement over dense-only

## Goal

Add keyword search to dense retrieval and measure the improvement.

## Checklist

### Concepts (~20 min)

- [ ] In `notes/hybrid.md`, explain BM25, why keyword search wins on exact terms (IDs, acronyms), why dense wins on paraphrase, and reciprocal rank fusion (RRF).

### Implement (~55 min)

- [ ] Add BM25 (`uv add rank-bm25`, or Postgres full-text search, or the store's built-in sparse support).
- [ ] Implement RRF: `score = Σ 1/(k + rank_i)` with k around 60; make weights configurable.
- [ ] Create a `HybridRetriever` behind your retriever interface.

### Measure (~35 min)

- [ ] Run dense-only, BM25-only, and hybrid on the eval set; compare recall@k, MRR, and nDCG overall and by question type.
- [ ] Find 5 questions fixed by hybrid and 3 that got worse; explain each.
- [ ] Record latency overhead and write the result in `m3-rag/evals/experiments.md`.

## Definition of Done

- [ ] Hybrid retriever implemented with tests.
- [ ] Table showing dense, BM25, and hybrid metrics with analysis.

## Gotchas

- Tokenization for BM25 matters (case, punctuation, stemming); test your analyzer on identifiers.

Next: [Day 79: Reranking](day79.md)

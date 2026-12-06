# Day 77: Retrieval metrics

[Roadmap](../../README.md) · Previous: [Day 76](day76.md) · Next: [Day 78](../day78_day84/day78.md)

**Focus:** Retrieval metrics
**Time box:** ~1.5–2 hrs
**Deliverable:** script reporting metrics for baseline retriever

## Goal

Measure retrieval with standard metrics and record your baseline.

## Checklist

### Concepts (~25 min)

- [ ] In `notes/retrieval-metrics.md`, define hit@k, recall@k, precision@k, MRR, and nDCG with a tiny worked example for each.

### Implement (~50 min)

- [ ] Create `m3-rag/evals/retrieval_metrics.py` with pure functions for each metric and unit tests with hand-computed expected values.
- [ ] Create `run_retrieval_eval.py` that runs the retriever over `rag_eval.jsonl` and writes per-question results and a summary (config, embedding model, chunker, k, date).
- [ ] Slice results by question type and tags.

### Baseline (~35 min)

- [ ] Run the baseline dense retriever; record recall@1/3/5/10, MRR, nDCG@10, and latency in `m3-rag/evals/baseline_retrieval.md`.
- [ ] Read the 10 worst questions and categorize the failure cause (vocabulary mismatch, chunking, wrong doc type, label issue).

## Definition of Done

- [ ] Metrics code has tests with hand-computed values.
- [ ] Baseline retrieval results and failure categories recorded.

## Gotchas

- Evaluate retrieval separately from generation so you know which part to fix.

Next: [Day 78: Hybrid search](../day78_day84/day78.md)

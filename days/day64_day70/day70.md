# Day 70: Chunk evaluation

[Roadmap](../../README.md) · Previous: [Day 69](day69.md) · Next: [Day 71](../day71_day77/day71.md)

**Focus:** Chunk evaluation
**Time box:** ~1.5–2 hrs
**Deliverable:** table of hit@k vs chunk size

## Goal

Measure how chunk size affects retrieval instead of guessing.

## Checklist

### Build a small retrieval eval (~35 min)

- [ ] Create 30 questions from your corpus, each with the document (and ideally passage) that answers it, in `m3-rag/evals/chunk_eval.jsonl`.
- [ ] Label them yourself or review synthetic ones by hand.

### Experiment (~55 min)

- [ ] For chunk sizes 128, 256, 512, 1024, and 2048 tokens (with 0% and 15% overlap), build an index and compute hit@1, hit@3, hit@5 and MRR on the 30 questions.
- [ ] Record index size, number of chunks, and query latency per configuration.
- [ ] Run the grid from a script and save results as a CSV.

### Analyze (~25 min)

- [ ] Plot hit@5 versus chunk size and discuss the trade-off between precision (small chunks) and context (large chunks).
- [ ] Look at 5 failures per best/worst configuration and decide whether the problem is chunking, embedding, or labeling.
- [ ] Write the recommended chunk size and overlap for your corpus.

## Definition of Done

- [ ] Grid results CSV and a hit@k vs chunk-size plot.
- [ ] Recommended chunk configuration with evidence.

## Gotchas

- With 30 questions, differences of one question are noise; do not over-interpret.

Next: [Day 71: Metadata enrichment](../day71_day77/day71.md)

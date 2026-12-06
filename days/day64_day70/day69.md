# Day 69: Chunking strategies

[Roadmap](../../README.md) · Previous: [Day 68](day68.md) · Next: [Day 70](day70.md)

**Focus:** Chunking strategies
**Time box:** ~1.5–2 hrs
**Deliverable:** comparison on one corpus

## Goal

Compare chunking strategies on one corpus and see how each changes what gets retrieved.

## Checklist

### Concepts (~20 min)

- [ ] In `notes/chunking.md`, define fixed-size, recursive, semantic, structure-aware (by heading), sentence-window, and parent-child chunking, with overlap and its cost.

### Implement (~50 min)

- [ ] In `m3-rag/ingest/chunkers.py`, implement fixed-size with overlap, recursive-by-separators, and heading-aware chunkers with a common interface returning chunks plus metadata (source, section, char offsets).
- [ ] Add token counting so chunk sizes are measured in tokens.
- [ ] Optional: a parent-child chunker that embeds small chunks but returns the larger parent.

### Compare (~40 min)

- [ ] Apply each chunker to the same 50 documents; compute chunk count, mean/median/p95 size, and the share of chunks that start or end mid-sentence.
- [ ] Pick 10 questions and inspect, for each chunker, whether the answer is contained in one chunk.
- [ ] Write findings in `notes/chunking.md` and note which chunker you will test on Day 70.

## Definition of Done

- [ ] At least three chunkers implemented behind one interface, with tests.
- [ ] Comparison table of chunk statistics and a manual answer-containment check.

## Gotchas

- Chunk size in characters is not tokens; models and costs use tokens.

Next: [Day 70: Chunk evaluation](day70.md)

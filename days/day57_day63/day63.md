# Day 63: Similarity search

[Roadmap](../../README.md) · Previous: [Day 62](day62.md) · Next: [Day 64](../day64_day70/day64.md)

**Focus:** Similarity search
**Time box:** ~1.5–2 hrs
**Deliverable:** benchmark of brute force vs FAISS on 100k vectors

## Goal

Understand approximate nearest neighbor search and measure the recall versus speed trade-off.

## Checklist

### Concepts (~25 min)

- [ ] In `notes/ann.md`, explain brute-force search, why it stops scaling, IVF (clusters), HNSW (graph), product quantization, and the recall/latency/memory trade-off.

### Benchmark (~65 min)

- [ ] Generate 100,000 vectors (random or from your embeddings, dimension 384–768) and 200 query vectors.
- [ ] `uv add faiss-cpu`; implement brute-force search with NumPy and with FAISS `IndexFlatIP`.
- [ ] Build an IVF index and an HNSW index; vary the key parameters (`nprobe`, `efSearch`).
- [ ] For each setting, compute recall@10 against the exact results, queries per second, p95 latency, and index memory.
- [ ] Plot recall vs latency.

### Conclusions (~20 min)

- [ ] Write when exact search is fine (small corpora) and when you need ANN.
- [ ] Record your recommendation for the corpus size you expect.

## Definition of Done

- [ ] Benchmark table covers brute force, IVF, and HNSW with recall, latency, and memory.
- [ ] Recall-vs-latency plot saved.

## Gotchas

- Random vectors have no structure; real embeddings behave differently, so confirm the winner on your own data.

Next: [Day 64: Vector databases](../day64_day70/day64.md)

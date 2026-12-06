# Day 64: Vector databases

[Roadmap](../../README.md) · Previous: [Day 63](../day57_day63/day63.md) · Next: [Day 65](day65.md)

**Focus:** Vector databases
**Time box:** ~1.5–2 hrs
**Deliverable:** same dataset loaded into pgvector and one other store

## Goal

Learn what a vector database adds and run the same dataset in pgvector and one other store.

## Checklist

### Concepts (~25 min)

- [ ] In `notes/vector-dbs.md`, compare pgvector, Qdrant, Chroma, and a managed service: filtering, hybrid search, scaling, operations, security, and cost. Note which your company supports.

### Hands-on (~65 min)

- [ ] Start Postgres with the pgvector extension locally (Docker, using an approved image) and a second store (Qdrant or Chroma locally).
- [ ] Create a table/collection for your 100–1,000 documents with vector, text, and metadata columns; add an HNSW or IVF index.
- [ ] Load the same data into both; run the same 10 queries and compare results, latency, and ease of use.
- [ ] Write a small `VectorStore` interface (`upsert`, `search`, `delete`) with two implementations so you can swap them later.

### Wrap-up (~15 min)

- [ ] Write the recommendation for your capstone and why, with the trade-offs.

## Definition of Done

- [ ] Same data loaded into pgvector and one other store, with identical queries compared.
- [ ] A swappable `VectorStore` interface with two implementations.
- [ ] Recommendation written.

## Gotchas

- Pin image versions; do not expose database ports beyond localhost; keep credentials in `.env`.

Next: [Day 65: Metadata & filtering](day65.md)

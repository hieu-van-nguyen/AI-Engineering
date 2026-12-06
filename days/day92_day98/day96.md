# Day 96: Memory

[Roadmap](../../README.md) · Previous: [Day 95](day95.md) · Next: [Day 97](day97.md)

**Focus:** Memory
**Time box:** ~1.5–2 hrs
**Deliverable:** agent with persistent memory store

## Goal

Give an agent memory that persists across sessions, and control what it stores.

## Checklist

### Concepts (~20 min)

- [ ] In `notes/memory.md`, distinguish short-term (conversation), working (scratchpad), episodic (past runs), and semantic (facts/preferences) memory, and note privacy and staleness risks.

### Build (~65 min)

- [ ] Implement a `MemoryStore` (SQLite plus embeddings from Month 3) with `remember(fact, tags, ttl)`, `recall(query, k)`, `forget(id)`, and `list()`.
- [ ] Expose `remember` and `recall` as tools; instruct the agent when to use them (stable user preferences, not every message).
- [ ] Store provenance (source, timestamp) and a confidence; deduplicate near-identical facts.
- [ ] Never store secrets or sensitive data; add a filter and a test for it.

### Test (~30 min)

- [ ] Offline tests: store/recall ranking, TTL expiry, deduplication, forget, and the secret filter.
- [ ] Run a two-session scenario: tell the agent a preference in session 1 and verify it uses it in session 2; try a contradicting update and see which wins.

## Definition of Done

- [ ] Agent with persistent memory tools, provenance, TTL, deduplication, and tests.
- [ ] Two-session scenario recorded, including a contradiction case.

## Gotchas

- Unbounded memory becomes noise; require tags, expiry, and periodic cleanup.

Next: [Day 97: Review](day97.md)

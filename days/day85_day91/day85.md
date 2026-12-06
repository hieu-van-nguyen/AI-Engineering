# Day 85: Advanced patterns

[Roadmap](../../README.md) · Previous: [Day 84](../day78_day84/day84.md) · Next: [Day 86](day86.md)

**Focus:** Advanced patterns
**Time box:** ~1.5–2 hrs
**Deliverable:** `notes/advanced-rag.md`

## Goal

Understand advanced RAG patterns and when they are worth their complexity.

## Checklist

### Read (~50 min)

- [ ] Read about GraphRAG, agentic retrieval (the model decides what to search and when), multi-hop retrieval, and long-context vs RAG trade-offs from LlamaIndex docs, Chip Huyen's *AI Engineering*, and a current survey (search them).

### Write `notes/advanced-rag.md` (~50 min)

- [ ] For each pattern: problem it targets, how it works, cost/latency, and when not to use it.
- [ ] Include a table: long context vs RAG vs hybrid, on cost per query, latency, freshness, citation quality, and failure modes (lost in the middle).
- [ ] Run a tiny experiment: put one 30-page document fully in context versus RAG on the same 10 questions; compare accuracy, latency, and cost.

### Decide (~15 min)

- [ ] Write which pattern you may add to your capstone and the evidence you would need first.

## Definition of Done

- [ ] `notes/advanced-rag.md` covers four patterns plus the long-context table.
- [ ] Small long-context vs RAG experiment recorded.

## Gotchas

- Do not add graph or agentic complexity until the basic retrieval eval proves the need.

Next: [Day 86: API + UI](day86.md)

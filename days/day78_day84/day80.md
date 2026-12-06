# Day 80: Query transformation

[Roadmap](../../README.md) · Previous: [Day 79](day79.md) · Next: [Day 81](day81.md)

**Focus:** Query transformation
**Time box:** ~1.5–2 hrs
**Deliverable:** experiment on eval set

## Goal

Improve retrieval with query rewriting and test which transformations help.

## Checklist

### Concepts (~20 min)

- [ ] In `notes/query-transformation.md`, explain rewriting, multi-query, HyDE (hypothetical document embeddings), decomposition of multi-part questions, and condensing follow-up questions using chat history.

### Implement (~55 min)

- [ ] Add three transformers behind one interface: (1) rewrite to a standalone keyword-rich query, (2) multi-query (3 paraphrases, merged with RRF), (3) HyDE.
- [ ] Add a follow-up condenser that turns "what about the second one?" into a standalone question given history.
- [ ] Use a small cheap model, temperature 0, structured output, and cache results.

### Measure (~35 min)

- [ ] Run each transformer on the eval set; add a small set of 10 conversational follow-ups.
- [ ] Compare recall@5, MRR, latency, and cost against the Day 79 best.
- [ ] Record which question types benefit (vague, multi-hop) and which get worse.

## Definition of Done

- [ ] Three query transformers plus a follow-up condenser implemented and tested.
- [ ] Experiment table with metrics, latency, and cost.

## Gotchas

- Transformations add an LLM call to every query; only keep those that pay for themselves.

Next: [Day 81: Review](day81.md)

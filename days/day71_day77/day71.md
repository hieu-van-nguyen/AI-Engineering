# Day 71: Metadata enrichment

[Roadmap](../../README.md) · Previous: [Day 70](../day64_day70/day70.md) · Next: [Day 72](day72.md)

**Focus:** Metadata enrichment
**Time box:** ~1.5–2 hrs
**Deliverable:** ingestion pipeline adding context per chunk

## Goal

Add context to chunks so they stay meaningful when retrieved alone.

## Checklist

### Concepts (~20 min)

- [ ] Read Anthropic's write-up on contextual retrieval and notes on title/summary enrichment (search for current versions); in `notes/enrichment.md`, explain why an isolated chunk like "it increased 3%" is unretrievable.

### Implement (~60 min)

- [ ] Extend ingestion to prepend or attach per-chunk context: document title, section path, and a short model-generated context sentence situating the chunk.
- [ ] Generate contexts with your `llm_client.py` using a small, cheap model, with structured output and a hard length cap.
- [ ] Cache generated contexts by chunk hash so re-ingestion does not repeat the cost.
- [ ] Store both the raw chunk and the contextualized text; embed the contextualized text, show the raw chunk to the generator.

### Evaluate (~30 min)

- [ ] Re-run the Day 70 eval with and without enrichment; report hit@k and MRR change.
- [ ] Record the extra ingestion cost and time per 1,000 chunks.

## Definition of Done

- [ ] Ingestion pipeline adds title, section path, and generated context per chunk, with caching.
- [ ] Before/after retrieval metrics and cost recorded.

## Gotchas

- Generated context can be wrong; sample 20 and check them, and keep the context text separate from the source text.

Next: [Day 72: Incremental ingestion](day72.md)

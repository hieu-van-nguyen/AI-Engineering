# Day 74: Review

[Roadmap](../../README.md) · Previous: [Day 73](day73.md) · Next: [Day 75](day75.md)

**Focus:** Review
**Time box:** ~1–2 hrs (review day)
**Deliverable:** `notes/week10.md`

## Goal

Consolidate Week 10 and record the ingestion design decisions.

## Checklist

### Clean up (~30 min)

- [ ] Run tests and lint; remove dead code; make sure the pipeline runs from a README command.

### Decision record (~35 min)

- [ ] Write `notes/week10.md`: chosen loaders, chunker and size, enrichment on/off, vector store, versioning scheme, and the evidence for each choice.
- [ ] List known quality issues (tables, scanned files, duplicates) and a plan for each.

### Flashcards and check (~20 min)

- [ ] 10 flashcards on loading, chunking, enrichment, idempotency, and versioning.
- [ ] Self-check: explain why re-embedding is needed when the embedding model changes.

### Plan Week 11 (~15 min)

- [ ] Skim Days 75–81; tick Days 68–74 in `notes/progress.md`; commit.

## Definition of Done

- [ ] `notes/week10.md` has decisions with evidence, issues, and flashcards.
- [ ] Pipeline and tests run cleanly.

## Gotchas

- Writing down why you chose something now saves hours of re-deciding later.

Next: [Day 75: Baseline RAG](day75.md)

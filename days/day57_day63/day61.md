# Day 61: RAG overview

[Roadmap](../../README.md) · Previous: [Day 60](day60.md) · Next: [Day 62](day62.md)

**Focus:** RAG overview
**Time box:** ~1.5–2 hrs
**Deliverable:** chunk → embed → index → retrieve → generate), failure modes → architecture diagram in `notes/rag.md`

## Goal

Understand why and how retrieval-augmented generation works and where it fails, before building it.

## Checklist

### Read (~40 min)

- [ ] Read the RAG chapters of Chip Huyen's *AI Engineering* and an introductory RAG guide from LlamaIndex or LangChain docs (search for current versions).
- [ ] In `notes/rag.md`, explain in your own words what RAG solves (private, fresh, or large knowledge; citations) and what it does not (reasoning gaps, bad sources).

### Draw the architecture (~30 min)

- [ ] Diagram the pipeline: ingest → parse → chunk → embed → index → retrieve → (rerank) → prompt → generate → evaluate.
- [ ] Label each stage with its inputs, outputs, and one typical failure.

### Failure modes (~30 min)

- [ ] List at least 10 failure modes with examples: missing document, bad parsing, chunk splits an answer, embedding mismatch, wrong top-k, stale index, irrelevant context distracts the model, ignoring context, hallucinated citation, permission leak.
- [ ] For each, write how you would detect it (a metric or a test), tying to evals.

### Plan Month 3 (~15 min)

- [ ] Choose the corpus you will use all month (public docs or your own notes; no confidential data) and write why it suits evaluation (questions with known answers).

## Definition of Done

- [ ] `notes/rag.md` contains the architecture diagram and the failure-mode table with detection methods.
- [ ] Month 3 corpus chosen and justified.

## Gotchas

- RAG quality is mostly retrieval quality; plan to measure retrieval separately from generation.

Next: [Day 62: Embedding models](day62.md)

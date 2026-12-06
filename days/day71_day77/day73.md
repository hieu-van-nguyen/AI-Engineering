# Day 73: Pipeline project

[Roadmap](../../README.md) · Previous: [Day 72](day72.md) · Next: [Day 74](day74.md)

**Focus:** Pipeline project
**Time box:** ~3–4 hrs (project day)
**Deliverable:** indexed corpus of 500+ docs

## Goal

Build ingestion for a real corpus of 500+ documents and measure the result.

## Checklist

### Choose and prepare the corpus (~30 min)

- [ ] Use public documentation (an open-source project's docs), arXiv papers you may use, or company docs you are explicitly cleared to use; record source and license in `m3-rag/corpus/README.md`.
- [ ] Download into `m3-rag/corpus/raw/` (gitignored if large) with a manifest.

### Run the pipeline (~100 min)

- [ ] Use your loaders, best chunker (Day 70), enrichment (Day 71), and incremental pipeline (Day 72) to ingest 500+ documents into your chosen vector store.
- [ ] Log failures and quarantine unparseable files with reasons; fix at least the top 3 failure causes.
- [ ] Estimate and record total cost, time, chunk count, and index size.

### Validate (~60 min)

- [ ] Spot-check 20 random chunks against their sources.
- [ ] Run a quick set of 15 queries and check that results are sensible.
- [ ] Run the pipeline again and confirm zero changes.
- [ ] Write `m3-rag/corpus/INGESTION_REPORT.md` with numbers and open issues.

## Definition of Done

- [ ] 500+ documents ingested and indexed, with failures logged.
- [ ] Ingestion report with cost, time, counts, and quality checks.
- [ ] Second run reports no changes.

## Gotchas

- Do not commit raw corpora that you do not have the right to redistribute.

Next: [Day 74: Review](day74.md)

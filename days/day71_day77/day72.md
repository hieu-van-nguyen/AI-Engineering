# Day 72: Incremental ingestion

[Roadmap](../../README.md) · Previous: [Day 71](day71.md) · Next: [Day 73](day73.md)

**Focus:** Incremental ingestion
**Time box:** ~1.5–2 hrs
**Deliverable:** idempotent ingestion job

## Goal

Make ingestion safe to re-run: idempotent, incremental, and able to handle changes and deletions.

## Checklist

### Design (~25 min)

- [ ] In `notes/incremental-ingestion.md`, write the rules: stable `doc_id`, content hash per document and per chunk, `index_version` including model name and chunking config, soft delete vs hard delete.

### Implement (~55 min)

- [ ] Build `m3-rag/ingest/pipeline.py` with a manifest (SQLite or JSON) of `doc_id`, hash, chunk ids, embedding model, config version, and timestamp.
- [ ] On each run: skip unchanged documents, re-chunk and upsert changed ones (deleting stale chunks), and remove documents that disappeared.
- [ ] Re-embed everything when the embedding model or chunking config version changes, writing to a new index and swapping.
- [ ] Log counts: added, updated, deleted, skipped, failed.

### Test (~30 min)

- [ ] Tests: running twice produces no changes; editing a file updates only its chunks; deleting a file removes its chunks; a failure midway can be resumed without duplicates.

## Definition of Done

- [ ] Idempotent ingestion with a manifest, and the four tests pass.
- [ ] Index/model/config versioning documented.

## Gotchas

- Duplicated chunks silently inflate retrieval results; add a uniqueness check on chunk id.

Next: [Day 73: Pipeline project](day73.md)

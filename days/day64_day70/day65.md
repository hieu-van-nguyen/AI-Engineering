# Day 65: Metadata & filtering

[Roadmap](../../README.md) · Previous: [Day 64](day64.md) · Next: [Day 66](day66.md)

**Focus:** Metadata & filtering
**Time box:** ~1.5–2 hrs
**Deliverable:** queries with filters by source/date/tenant

## Goal

Use metadata and filters so retrieval respects source, date, and tenant boundaries.

## Checklist

### Schema (~25 min)

- [ ] Design a metadata schema: `doc_id`, `source`, `title`, `created_at`, `tags`, `tenant_id`, `access_level`; write it in `notes/metadata.md`.
- [ ] Explain pre-filtering vs post-filtering and why post-filtering can return too few results.

### Implement (~55 min)

- [ ] Extend your `VectorStore` to store metadata and accept a filter (equality, range, list membership).
- [ ] Create a synthetic multi-tenant dataset (3 tenants, 200 documents) with dates and tags.
- [ ] Write queries: filter by source, by date range, by tag, and by tenant.
- [ ] Verify with tests that a query for tenant A never returns tenant B documents, even when tenant B documents are the nearest neighbors.

### Measure (~25 min)

- [ ] Measure latency with and without filters at several selectivity levels (1%, 10%, 50%).
- [ ] Add database indexes on the metadata columns used in filters and compare.

## Definition of Done

- [ ] Filtered search implemented and tested, including the tenant-isolation test.
- [ ] Latency table with and without filters.

## Gotchas

- Tenant isolation must be enforced in code, not by prompt; test it so a refactor cannot break it.

Next: [Day 66: Mini project](day66.md)

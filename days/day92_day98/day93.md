# Day 93: Tool design

[Roadmap](../../README.md) · Previous: [Day 92](day92.md) · Next: [Day 94](day94.md)

**Focus:** Tool design
**Time box:** ~1.5–2 hrs
**Deliverable:** 5 well-designed tools with tests

## Goal

Design five tools that a model can use correctly and safely.

## Checklist

### Principles (~25 min)

- [ ] In `notes/tool-design.md`, write rules: clear verb-noun names, descriptions that say when to use and when not to, narrow typed parameters, enums over free text, small useful outputs, actionable error messages, idempotency, and least privilege.

### Build five tools (~60 min)

- [ ] In `m4-agents/tools/`, implement five tools over synthetic data, for example: `search_docs`, `read_file` (sandboxed to a folder), `list_tickets`, `create_ticket_draft` (a draft, not a real change), and `get_weather` or `lookup_customer` (stubbed).
- [ ] Each tool has a pydantic argument model, output truncation, timeouts, and errors returned as readable results.
- [ ] Make write-like tools idempotent with an `idempotency_key`, and have dangerous ones return a "proposed action" instead of executing.

### Test (~30 min)

- [ ] Offline tests for success, invalid arguments, not found, timeout, truncation, path traversal (`../../etc/passwd` must fail), and idempotent repeat calls.
- [ ] Try the tools with a real model on 10 prompts; record wrong-tool or wrong-argument cases and rewrite descriptions until they improve.

## Definition of Done

- [ ] Five tools with schemas, safe error handling, and passing tests.
- [ ] Description revisions recorded with before/after results.

## Gotchas

- Treat tool arguments as untrusted input, exactly like user input to a web form.

Next: [Day 94: Workflow patterns](day94.md)

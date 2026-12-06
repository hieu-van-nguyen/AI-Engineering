# Day 95: Context management

[Roadmap](../../README.md) · Previous: [Day 94](day94.md) · Next: [Day 96](day96.md)

**Focus:** Context management
**Time box:** ~1.5–2 hrs
**Deliverable:** agent that compacts history automatically

## Goal

Keep long-running agents within the context window and the budget.

## Checklist

### Concepts (~20 min)

- [ ] In `notes/context.md`, explain context budgeting, truncation strategies, summarization/compaction, scratchpad notes, prompt caching, and "lost in the middle".

### Build (~65 min)

- [ ] Extend the Day 92 agent with a `ContextManager`: count tokens per message, enforce a budget, truncate oversized tool outputs (keep head and tail with a marker), and compact old turns into a summary when usage passes a threshold (for example 70%).
- [ ] Keep the system prompt and the original goal pinned, and keep the last N turns verbatim.
- [ ] Add prompt caching where your provider supports it (check current docs) and record the token cost difference.

### Evaluate (~30 min)

- [ ] Run a long task (30+ steps, large tool outputs) with and without compaction; compare success, tokens, cost, and whether key facts were lost.
- [ ] Write down what the summary dropped and how you would protect critical facts (pinned notes).

## Definition of Done

- [ ] Agent compacts history automatically and respects a token budget.
- [ ] Experiment compares behavior with and without compaction.

## Gotchas

- Summaries lose details; keep decisions and constraints in an explicit pinned notes field.

Next: [Day 96: Memory](day96.md)

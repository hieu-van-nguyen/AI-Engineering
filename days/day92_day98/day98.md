# Day 98: LangGraph

[Roadmap](../../README.md) · Previous: [Day 97](day97.md) · Next: [Day 99](../day99_day105/day99.md)

**Focus:** LangGraph
**Time box:** ~1.5–2 hrs
**Deliverable:** same agent re-implemented in LangGraph

## Goal

Re-implement your agent in LangGraph and judge what the framework adds.

## Checklist

### Learn (~35 min)

- [ ] Read the LangGraph docs on state, nodes, edges, conditional edges, and checkpointers (search current docs); `uv add langgraph`.
- [ ] In `notes/langgraph.md`, write how its concepts map to your Day 92 loop.

### Rebuild (~60 min)

- [ ] In `m4-agents/langgraph/`, define a typed state (messages, step count, budget), nodes (`call_model`, `run_tools`), and a conditional edge (continue vs end).
- [ ] Reuse your Day 93 tools and add the same stop conditions and budget checks.
- [ ] Add a checkpointer, run, interrupt, and resume from a saved state.
- [ ] Visualize the graph (Mermaid output) and save it.

### Compare (~25 min)

- [ ] Run both implementations on the same 5 tasks; compare success, steps, tokens, and your lines of code.
- [ ] Write a verdict: what LangGraph gave you (persistence, streaming, visualization) and what it cost (abstraction, debugging).

## Definition of Done

- [ ] Equivalent LangGraph agent with checkpointing and a saved graph diagram.
- [ ] Side-by-side comparison with a written verdict.

## Gotchas

- Pin the framework version; APIs change quickly.

Next: [Day 99: Other frameworks](../day99_day105/day99.md)

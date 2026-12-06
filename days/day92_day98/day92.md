# Day 92: Agent loop from scratch

[Roadmap](../../README.md) · Previous: [Day 91](../day85_day91/day91.md) · Next: [Day 93](day93.md)

**Focus:** Agent loop from scratch
**Time box:** ~2 hrs
**Deliverable:** tool → observation → LLM) with no framework → 100-line agent with a stop condition and step limit

## Goal

Write the core agent loop without a framework so you understand every part.

## Checklist

### Design (~15 min)

- [ ] In `m4-agents/loop/README.md`, sketch the loop: messages → model → tool calls → execute → append observations → repeat until final answer, step limit, or budget exhausted.

### Build (~70 min)

- [ ] In `m4-agents/loop/agent.py`, implement `run_agent(goal, tools, max_steps, budget)` in about 100 lines using your `llm_client.py` and Day 18 tool registry.
- [ ] Return a typed `AgentResult` with final answer, steps (thought summary, tool name, args, result, tokens, latency), stop reason, and total cost.
- [ ] Stop conditions: final answer, `max_steps`, token or cost budget, repeated identical tool calls (loop detection), and a tool error cap.
- [ ] Print each step in a readable trace.

### Test (~35 min)

- [ ] Use the Day 20 `FakeLLM` to test: normal completion, step limit reached, loop detection, tool failure recovery, and invalid tool arguments.
- [ ] Run it on 3 real tasks with 2–3 tools (search docs, calculator, file reader over a sandbox folder) and save traces.

## Definition of Done

- [ ] Framework-free agent of roughly 100 lines with five stop conditions.
- [ ] Offline tests for each stop condition pass; three real traces saved.

## Gotchas

- Always have a hard step and cost cap; unbounded loops spend real money.

Next: [Day 93: Tool design](day93.md)

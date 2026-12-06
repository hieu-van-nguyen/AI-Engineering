# Day 99: Other frameworks

[Roadmap](../../README.md) · Previous: [Day 98](../day92_day98/day98.md) · Next: [Day 100](day100.md)

**Focus:** Other frameworks
**Time box:** ~1.5–2 hrs
**Deliverable:** comparison matrix in notes

## Goal

Survey other agent frameworks quickly and build a comparison you can reuse.

## Checklist

### Skim three frameworks (~60 min)

- [ ] Read the quickstarts for the OpenAI Agents SDK, the Claude Agent SDK, and one more (CrewAI, AutoGen, or PydanticAI) from their current docs.
- [ ] For each, build the smallest example (one tool, one handoff or sub-task) in `m4-agents/frameworks/<name>/`; spend at most 15 minutes per example.

### Comparison matrix (~40 min)

- [ ] In `notes/framework-matrix.md`, compare: core abstraction, tool definition style, multi-agent support, tracing/observability, state/persistence, human-in-the-loop, typing, provider lock-in, maturity, license, and your effort to get a working demo.
- [ ] Record each framework's version and the date you checked.

### Decide (~15 min)

- [ ] Write when you would pick each, and for which of your own projects.

## Definition of Done

- [ ] Three small working examples and a dated comparison matrix.
- [ ] Written preference with reasons.

## Gotchas

- Do not run unreviewed example code with real credentials; use a throwaway key with a spend limit.

Next: [Day 100: MCP concepts](day100.md)

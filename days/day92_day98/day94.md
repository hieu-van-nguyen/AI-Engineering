# Day 94: Workflow patterns

[Roadmap](../../README.md) · Previous: [Day 93](day93.md) · Next: [Day 95](day95.md)

**Focus:** Workflow patterns
**Time box:** ~1.5–2 hrs
**Deliverable:** one tiny example of each

## Goal

Implement the five common workflow patterns and learn when each fits.

## Checklist

### Concepts (~20 min)

- [ ] From Anthropic's *Building Effective Agents*, summarize prompt chaining, routing, parallelization, orchestrator-workers, and evaluator-optimizer in `notes/workflows.md`, with one use case each.

### Build five tiny examples (~75 min)

In `m4-agents/workflows/`, create one small, testable script per pattern using synthetic tasks:

- [ ] Prompt chaining: outline → draft → polish, with a validation gate between steps.
- [ ] Routing: classify a request and send it to a specialized prompt or tool.
- [ ] Parallelization: run 3 independent checks concurrently (async) and aggregate.
- [ ] Orchestrator-workers: a planner splits a task into subtasks, workers handle them, and a synthesizer combines results.
- [ ] Evaluator-optimizer: a generator produces output, an evaluator critiques it against criteria, and the loop repeats at most 3 times.

### Compare (~20 min)

- [ ] For each, record the number of model calls, latency, and cost on one task; note which patterns increased quality enough to justify cost.

## Definition of Done

- [ ] Five runnable examples with offline tests using a fake model.
- [ ] Comparison table of calls, latency, and cost.

## Gotchas

- Each extra step multiplies error rates; validate between steps.

Next: [Day 95: Context management](day95.md)

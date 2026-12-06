# Day 91: Agent concepts

[Roadmap](../../README.md) · Previous: [Day 90](day90.md) · Next: [Day 92](../day92_day98/day92.md)

**Focus:** Agent concepts
**Time box:** ~1.5–2 hrs
**Deliverable:** `notes/agents.md` with decision tree

## Goal

Learn the vocabulary and decision rules for agents versus workflows, so you build agents only when they are the right tool.

## Checklist

### Read (~50 min)

- [ ] Read Anthropic's *Building Effective Agents* closely; also skim the ReAct paper abstract and a plan-and-execute explanation (search for current versions).
- [ ] In `notes/agents.md`, define: LLM workflow, agent, tool, observation, loop, stop condition, and environment feedback.

### Decision tree (~35 min)

- [ ] Draw a decision tree: Is the path known in advance? → workflow. Does the number of steps vary and need judgment? → agent. Can one prompt do it? → no agent.
- [ ] For each of 5 tasks you know (triage tickets, summarize PRs, research a topic, fix failing tests, book travel) decide workflow vs agent and justify with reliability, cost, and latency.

### Failure modes (~25 min)

- [ ] List 8 agent failure modes (looping, wrong tool, hallucinated arguments, runaway cost, goal drift, context overflow, unsafe action, silent failure) and one mitigation each.

## Definition of Done

- [ ] `notes/agents.md` has definitions, a decision tree, and the 5-task analysis.
- [ ] Eight failure modes with mitigations listed.

## Gotchas

- The best agent is often a workflow; add autonomy only where fixed paths fail.

Next: [Day 92: Agent loop from scratch](../day92_day98/day92.md)

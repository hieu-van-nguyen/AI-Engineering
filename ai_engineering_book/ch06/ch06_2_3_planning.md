# 6.2.3 Planning

[Book index](../../ai_engineering_book.md) · [Agents](ch06_2_agents.md) · Previous: [Tools](ch06_2_2_tools.md) · Next: [Agent Failure Modes and Evaluation](ch06_2_4_agent_failure_modes_and_evaluation.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand how agents decide what to do, how to structure and validate plans, and how to improve planning reliability.

## What planning is

Complex tasks need several steps in the right order. **Planning** is deciding which steps (and which tools) will achieve the goal under the given constraints (time, cost, permissions, available tools). A good plan is **valid** (uses real tools with proper arguments), **feasible** (within limits), and **effective** (reaches the goal efficiently).

Foundation models can propose plans in natural language, but they are not guaranteed to produce valid or optimal ones, so plans need checking.

## Planning styles

| Style | How it works | Pros | Cons |
|-------|--------------|------|------|
| **Interleaved (ReAct)** | Think, act, observe, repeat; no full plan up front | Adapts to what it finds; simple | Can wander, loop, or lose the goal |
| **Plan, then execute** | Produce a full plan first, then carry out the steps | Predictable; plan can be reviewed and validated before acting | Brittle if the world differs from assumptions |
| **Plan with replanning** | Plan, execute, and revise the plan when results differ | Balances structure and flexibility | More model calls |
| **Hierarchical** | A high-level plan with sub-plans for each step | Handles long tasks | More complexity |
| **Search-based** | Explore several candidate plans or branches and pick the best using a scoring or verification step | Higher quality on hard problems | Costly (see [Test Time Compute](../ch02/ch02_4_3_test_time_compute.md)) |

## Decouple planning from execution

A strong pattern is to **separate** generating a plan from running it:

1. **Generate** a plan (often as structured steps).
2. **Validate** it: do all tools exist? Are arguments well-formed? Is it within budget and permissions? Does it contain risky actions that need approval? Validation can use code rules, a second model call, or a human.
3. **Execute** step by step, with checks after each step.
4. **Re-plan** if a step fails or the observation changes the situation.

This allows you to catch bad plans **before** spending money or taking actions.

## Plan representation

- **Natural language steps:** easy for the model; ambiguous for code.
- **Structured plans** (lists of steps with tool names and arguments, or a graph of dependencies): easier to validate and execute, and allow **parallel** steps where there are no dependencies.
- Include for each step: the **goal**, the **tool**, the **arguments** (or how to get them), and the **expected result**, so success can be checked.

## Control flows in plans

| Flow | Meaning |
|------|---------|
| Sequential | Step B uses step A's result |
| Parallel | Independent steps run at the same time |
| Conditional | Choose a branch based on a result |
| Loop | Repeat until a condition holds (with a maximum count) |

Many frameworks represent these as graphs or state machines (see [Day 98: LangGraph](../../days/day92_day98/day98.md)), but you can implement them with ordinary code.

## Reflection and error correction

Agents improve reliability by **reviewing their own work**:

- **Check results after each step** against the expected outcome.
- **Critique and revise:** ask the model (or a separate evaluator) whether the plan or draft meets the goal, and fix issues.
- **Retry with changes** after errors, using the error message as feedback, with a limit on attempts.
- **Stop and ask** when the goal is ambiguous or the risk is high.

Reflection costs extra calls and can itself be wrong; use evaluation to confirm that it helps.

## Making plans better

- **Clear goals and constraints** in the instructions, including what "done" means.
- **Good tool descriptions** (planning errors often come from misunderstanding tools).
- **Examples** of successful plans for similar tasks.
- **Smaller scope** for each agent or step, using routing to specialized prompts.
- **Stronger models for planning,** cheaper ones for execution of simple steps.
- **Finetuning** on successful trajectories for specific domains, if prompting is not enough.
- **Human review** of plans for high-impact tasks.
- **Step, time, and cost limits** to prevent runaway behavior.

## Multi-agent setups

Sometimes several agents collaborate: a **supervisor** assigns work to specialist agents, or agents hand off to each other. This can help with separation of concerns and parallelism, but adds communication overhead and new failure modes. Use it only when a single agent with good tools is not enough.

## Takeaways

- Planning decides steps and tools; model-generated plans can be invalid, so validate them.
- Separate planning from execution to review plans before acting, and re-plan after surprises.
- Structured plans, reflection, good tool descriptions, and limits improve reliability.

## Self-check questions

1. What does it mean for a plan to be valid, feasible, and effective?
2. Why validate a plan before executing it?
3. Compare ReAct with plan-then-execute.
4. When is a multi-agent design worth its complexity?

## Hands-on tie-in with this roadmap

- [Day 91: Agent concepts](../../days/day85_day91/day91.md): ReAct and plan-and-execute.
- [Day 94: Workflow patterns](../../days/day92_day98/day94.md): chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer.
- [Day 109: Human-in-the-loop](../../days/day106_day112/day109.md): approval gates for risky actions.
- [Day 112: Multi-agent patterns](../../days/day106_day112/day112.md): supervisor, handoffs, and when it is not worth it.

Next: [Agent Failure Modes and Evaluation](ch06_2_4_agent_failure_modes_and_evaluation.md)

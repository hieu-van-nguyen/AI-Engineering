# 6.2.1 Agent Overview

[Book index](../../ai_engineering_book.md) · [Agents](ch06_2_agents.md) · Previous: [Agents](ch06_2_agents.md) · Next: [Tools](ch06_2_2_tools.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Define what an agent is, how it works at a high level, and when it is the right design.

## Definition

An **agent** is a system that **perceives an environment and acts on it** to achieve a goal. For foundation-model agents:

- The **environment** is whatever the agent works in: a codebase, a database, a website, a document set, a calendar, a company's systems.
- The **actions** are the **tools** it can use to read or change that environment (see [Tools](ch06_2_2_tools.md)).
- The **model** is the brain that decides which action to take next, based on the goal, the history, and what it observes.

The set of tools defines what the agent *can* do; the environment limits what it *may* do.

## The agent loop

```
Goal + context
   |
   v
[Model: think / plan]  ->  chooses an action (a tool call) or decides it is done
   ^                              |
   |                              v
   +----  observation  <----  [Tool executes in the environment]
```

A minimal loop in pseudocode:

```text
state = goal and instructions
repeat up to MAX_STEPS:
    decision = model(state)
    if decision is a final answer: return it
    result = run_tool(decision.tool, decision.arguments)   # with checks and permissions
    state = state + decision + result                      # manage context size
stop and report if the step limit or budget is reached
```

Key features: **multiple steps**, **tool use**, **feedback from the environment**, and a **stop condition** (done, step limit, budget, or error).

## A common pattern: ReAct

**ReAct** interleaves **reasoning** and **acting**: the model writes a short thought, takes an action, reads the observation, and repeats. Reasoning helps it choose actions; observations ground it in reality. Many agent frameworks follow this shape.

## Workflows versus agents

| Aspect | Workflow | Agent |
|--------|----------|-------|
| **Control flow** | Predefined by code (chain, route, parallelize) | Chosen by the model at run time |
| **Predictability** | High | Lower |
| **Cost and latency** | Easier to bound | Variable, can be large |
| **Testing** | Easier | Harder (many possible paths) |
| **Best for** | Well-understood tasks with known steps | Open-ended tasks where the steps are not known in advance |

See [Break Complex Tasks into Simpler Subtasks](../ch05/ch05_2_3_break_complex_tasks_into_simpler_subtasks.md) for workflow patterns. A sound rule: **use a workflow when you can describe the steps, and an agent only when you cannot.**

## Why agents are attractive

- They can **handle tasks** that need exploration: research, debugging, data analysis, multi-system operations.
- They adapt to **unexpected results** instead of failing on a fixed script.
- They can **use many tools** to reach a goal without custom code for every case.

## Why agents are hard

- **Errors compound.** If each step succeeds with probability 0.95, a task of 10 independent steps succeeds only about 0.95¹⁰ ≈ 0.60 of the time. Small per-step failure rates become large task failure rates.
- **Cost and latency add up** because each step is a model call, often with growing context.
- **Unpredictability:** the same goal may take different paths on different runs.
- **Safety:** actions in real systems have consequences, and tool outputs can carry injected instructions (see [Defenses Against Prompt Attacks](../ch05/ch05_3_4_defenses_against_prompt_attacks.md)).

## Autonomy levels

Increase autonomy gradually and only with evidence:

1. **Suggest:** the agent proposes; a human acts.
2. **Act with approval:** the agent prepares actions; a human confirms each risky one.
3. **Act with oversight:** the agent acts on low-risk tasks; humans review logs and handle exceptions.
4. **Act autonomously** within strict limits, with monitoring and the ability to stop it.

## Building blocks

- A capable **model** with reliable tool calling.
- **Tools** with clear descriptions and safe permissions.
- **Instructions** that define the goal, constraints, and stop conditions.
- **Memory and context management** ([Memory](ch06_3_memory.md)).
- **Limits:** maximum steps, time, tokens, cost, and tool calls.
- **Observability:** traces of every thought, action, and observation.
- **Human-in-the-loop** controls for risky steps.
- Optionally, an **orchestration framework** to manage state and control flow. Frameworks can help, but a simple loop you understand is a fine starting point; decide when to use a framework deliberately.

## Takeaways

- An agent is a model that perceives, decides, and acts through tools in a loop with a stop condition.
- Prefer workflows when steps are known; use agents for open-ended tasks, with limits and oversight.
- Error compounding is the central difficulty.

## Self-check questions

1. Describe the agent loop and its stop conditions.
2. If each step is 90% reliable, what is the chance that 5 independent steps all succeed?
3. When would you choose a workflow over an agent?

## Hands-on tie-in with this roadmap

- [Day 91: Agent concepts](../../days/day85_day91/day91.md): read about workflows versus agents, ReAct, and plan-and-execute; build a decision tree.
- [Day 92: Agent loop from scratch](../../days/day92_day98/day92.md): a small agent with a stop condition and step limit.
- [Day 98: LangGraph](../../days/day92_day98/day98.md): re-implement the same agent as a graph.
- [Day 99: Other frameworks](../../days/day99_day105/day99.md) and [Day 104: Review](../../days/day99_day105/day104.md): when to use a framework and when to stay raw.

Next: [Tools](ch06_2_2_tools.md)

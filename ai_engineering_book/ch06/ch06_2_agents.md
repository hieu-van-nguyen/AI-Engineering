# 6.2 Agents

[Book index](../../ai_engineering_book.md) · Previous: [RAG Beyond Texts](ch06_1_4_rag_beyond_texts.md) · Next: [Agent Overview](ch06_2_1_agent_overview.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

RAG gives a model better information. **Agents** give a model the ability to **act**: to use tools, take multiple steps, observe results, and adapt, in pursuit of a goal. Agents are the most ambitious pattern in AI engineering, and also the most failure-prone, because small errors compound over many steps.

Agent ideas build on earlier chapters: prompts for instructions, retrieval as a tool, structured output for tool calls, and evaluation to see where trajectories go wrong.

## What this section covers

| Topic | Question |
|-------|----------|
| [Agent Overview](ch06_2_1_agent_overview.md) | What is an agent, and when should you use one? |
| [Tools](ch06_2_2_tools.md) | What can an agent do, and how do you design tools? |
| [Planning](ch06_2_3_planning.md) | How does an agent decide what steps to take? |
| [Agent Failure Modes and Evaluation](ch06_2_4_agent_failure_modes_and_evaluation.md) | How do agents fail, and how do you measure them? |

The following section, [Memory](ch06_3_memory.md), covers how agents and chat applications keep information across steps and sessions.

## Principles to keep in mind

- **Start simple.** Use the least autonomy that solves the problem: a single prompt, then a fixed workflow, then an agent.
- **Constrain actions.** Limit tools, permissions, steps, and spending.
- **Keep humans in control** of high-impact actions.
- **Measure trajectories,** not only final answers.

## Self-check questions

1. How does an agent differ from a RAG system?
2. Why should you start with the least autonomous design that works?

## Hands-on tie-in with this roadmap

- [Day 91: Agent concepts](../../days/day85_day91/day91.md): workflows versus agents, ReAct, and plan-and-execute.
- [Day 92: Agent loop from scratch](../../days/day92_day98/day92.md): a framework-free agent loop.

Next: [Agent Overview](ch06_2_1_agent_overview.md)

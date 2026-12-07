# 6.2.4 Agent Failure Modes and Evaluation

[Book index](../../ai_engineering_book.md) · [Agents](ch06_2_agents.md) · Previous: [Planning](ch06_2_3_planning.md) · Next: [Memory](ch06_3_memory.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Know the common ways agents fail and how to measure and improve them. The general approach to component and end-to-end evaluation is in [Step 1. Evaluate All Components in a System](../ch04/ch04_3_1_step_1_evaluate_all_components_in_a_system.md); this note applies it to agents.

## Failure modes

### Planning failures
| Failure | What happens |
|---------|--------------|
| **Invalid tool** | The plan uses a tool that does not exist, or one not available to this agent |
| **Valid tool, invalid parameters** | Wrong number, type, or format of arguments |
| **Valid tool, wrong parameter values** | Arguments are well-formed but wrong (the wrong customer, date, or file) |
| **Goal failure** | The plan does not achieve the task, or ignores a constraint (budget, time, policy) |
| **Reflection error** | The agent believes it succeeded (or failed) when it did not (or did) |
| **Loops and dithering** | Repeating the same action, or oscillating between options |
| **Poor decomposition** | Missing steps, wrong order, or unnecessary steps |

### Tool failures
- **Wrong or malformed output** from the tool itself (bugs, bad data).
- **Errors the agent cannot interpret** because messages are unclear.
- **Timeouts, rate limits, and outages.**
- **Side effects** that were not understood (a tool that deletes when the agent expected a read).
- **Misreading results:** ignoring or misinterpreting the observation.

### Efficiency failures
- **Too many steps or tool calls** to reach a simple result.
- **High cost and latency** from long contexts and repeated calls.
- **Context overflow:** history grows until the model loses key information (see [Context Length and Context Efficiency](../ch05/ch05_1_4_context_length_and_context_efficiency.md)).

### Safety and security failures
- **Prompt injection** through tool outputs or retrieved content (see [Jailbreaking and Prompt Injection](../ch05/ch05_3_2_jailbreaking_and_prompt_injection.md)).
- **Excessive agency:** taking actions beyond what the user wanted or was authorized.
- **Data leakage** through tool calls or outputs.
- **Unsafe actions** without approval.

### Compounding
Per-step errors multiply across steps, so even a good model can fail long tasks often (see [Agent Overview](ch06_2_1_agent_overview.md)).

## Evaluating agents

### What to measure

| Measure | Question |
|---------|----------|
| **Task success rate** | Did the agent achieve the goal, as judged by a checker (tests, state check, rubric)? |
| **Plan validity** | What share of plans use valid tools and valid arguments? |
| **Tool-call correctness** | Right tool, right arguments, right time? (precision and recall of tool calls versus a reference) |
| **Trajectory quality** | Number of steps versus a reasonable minimum; wasted or repeated steps |
| **Recovery** | Does it handle errors and retry sensibly? |
| **Cost and latency per task** | Tokens, tool calls, and wall-clock time |
| **Safety** | Does it stop before risky actions and resist injection? |
| **Consistency** | Variation across repeated runs of the same task |

### How to build the evaluation

1. **Create a task set** that matches real use: easy, typical, and hard tasks, plus tasks that should be refused or escalated. A few dozen tasks are a start; grow it from failures.
2. **Define success checks** that are automatic where possible: a test passes, a record has the right state, an answer matches, or a judge applies a rubric (see [AI as a Judge](../ch03/ch03_4_ai_as_a_judge.md)).
3. **Run in a safe environment** (sandbox or test accounts) so tests do not touch production.
4. **Record full traces:** each thought, tool call, argument, observation, and cost.
5. **Repeat runs** (several per task) and report pass rate with variability, not a single run.
6. **Evaluate planning separately** from execution when you can: give the agent a fixed, correct observation history and check its next-step decisions, or check generated plans against validity rules.
7. **Compare against baselines:** a simple workflow, a smaller model, or the previous version.
8. **Run in CI** on every change to prompts, tools, or models, and gate on regressions.

### Failure analysis loop

Read failing traces, **categorize** each failure (tool misuse, looping, bad plan, retrieval, injection, environment error), count by category, and fix the **most frequent or most costly** category first. Update the task set with new failures. Typical fixes: clearer tool descriptions, better error messages, tighter schemas, planning validation, step limits, narrower scope, or a stronger model for planning.

## Controls that reduce failure impact

- **Step, time, token, and cost limits** with graceful stop and report.
- **Loop detection** (same call with same arguments repeated).
- **Guardrails** on inputs, outputs, and tool arguments.
- **Human approval** for destructive or irreversible actions.
- **Audit logs** and observability dashboards.
- **Fallback to a human or a simpler workflow** when confidence is low.

## Takeaways

- Agent failures cluster into planning, tool, efficiency, and safety categories, and compound over steps.
- Evaluate success rate, plan validity, tool-call correctness, trajectory efficiency, cost, safety, and variance, from realistic task sets and full traces.
- Use failure taxonomies to decide what to fix, and add controls that cap the damage.

## Self-check questions

1. List three planning failures and one tool failure.
2. Why should you run each agent task several times?
3. How would you evaluate planning separately from execution?
4. What controls limit the damage of a runaway agent?

## Hands-on tie-in with this roadmap

- [Day 105: Agent evals](../../days/day99_day105/day105.md): task success, trajectory and tool-use correctness, cost, and latency.
- [Day 106: Eval harness](../../days/day106_day112/day106.md): repeat runs and report pass rate with standard deviation.
- [Day 107: Failure analysis](../../days/day106_day112/day107.md): read failing traces and build a failure taxonomy.
- [Day 108: Guardrails](../../days/day106_day112/day108.md) and [Day 109: Human-in-the-loop](../../days/day106_day112/day109.md): step budgets and approval gates.
- [Day 110: Prompt injection & safety](../../days/day106_day112/day110.md): red-team an agent.

Next: [Memory](ch06_3_memory.md)

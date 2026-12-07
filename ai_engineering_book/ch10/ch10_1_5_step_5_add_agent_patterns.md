# 10.1.5 Step 5. Add Agent Patterns

[Book index](../../ai_engineering_book.md) · [AI engineering architecture](ch10_1_ai_engineering_architecture.md) · Previous: [Step 4. Reduce Latency with Caches](ch10_1_4_step_4_reduce_latency_with_caches.md) · Next: [Monitoring and Observability](ch10_2_monitoring_and_observability.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

See how agent patterns (loops, reflection, write actions, multiple agents) fit into the architecture, and how to keep them under control.

Agents themselves are covered in [Agents](../ch06/ch06_2_agents.md); this note is about where they plug into the larger system.

## Why add agent patterns

Up to Step 4, the pipeline is mostly a fixed sequence: build context, call a model, check the result. Some tasks need the model to **decide what to do next**, repeat steps, use many tools, or **change things in the world**. Agent patterns add that flexibility, along with new risk.

## Common patterns

| Pattern | Idea | Typical use |
|---------|------|-------------|
| **Loop with tools** | Model chooses an action, sees the result, repeats until done ([Agent Overview](../ch06/ch06_2_1_agent_overview.md)) | Research, troubleshooting, multi-step tasks |
| **Planning, then execution** | Produce a plan, validate it, then run steps ([Planning](../ch06/ch06_2_3_planning.md)) | Tasks with costly or irreversible steps |
| **Reflection and self-critique** | The model (or a second one) reviews its output and revises | Quality-sensitive writing and code |
| **Evaluator-optimizer** | One component generates, another scores; iterate until good enough | Tasks with clear criteria |
| **Routing** | A first step selects a specialized prompt or sub-workflow | Mixed workloads |
| **Parallelization** | Run independent sub-tasks at once; aggregate results | Latency reduction, voting |
| **Orchestrator and workers** | A lead agent splits work for sub-agents | Large tasks that decompose |
| **Multi-agent collaboration** | Several role-specific agents hand off work | Complex workflows; often not worth the added complexity |
| **Human in the loop** | Pause for approval at risky steps | Destructive or high-value actions |

Prefer the **simplest pattern that works**. A fixed workflow with one or two model calls is cheaper, faster, and easier to debug than an open-ended agent.

## Write actions

Reading information is low-risk; **writing** (sending an email, changing a record, running a command, making a purchase) is where agents can do harm.

Controls:

- **Least privilege:** give tools only the permissions they need.
- **Allow-lists** of tools and argument validation.
- **Approval gates** for destructive or irreversible actions ([Day 109: Human-in-the-loop](../../days/day106_day112/day109.md)).
- **Dry-run modes** and previews of what would change.
- **Idempotency** so retries do not repeat effects.
- **Sandboxing** for code execution and file access.
- **Audit logs** of every action and its inputs ([Logs and Traces](ch10_2_2_logs_and_traces.md)).
- **Budgets** on steps, time, and spend ([Step 2. Put in Guardrails](ch10_1_2_step_2_put_in_guardrails.md)).

## How agents change the architecture

| Component | Effect of adding agents |
|-----------|-------------------------|
| **Latency** | Many sequential model calls; total time adds up |
| **Cost** | Token use multiplies with steps and retries |
| **Reliability** | Errors compound across steps (see the example below) |
| **Evaluation** | Must evaluate trajectories and tool use, not only final answers ([Agent Failure Modes and Evaluation](../ch06/ch06_2_4_agent_failure_modes_and_evaluation.md)) |
| **Observability** | Needs full traces of every step ([Logs and Traces](ch10_2_2_logs_and_traces.md)) |
| **Security** | Larger attack surface through tools and untrusted content ([Defenses Against Prompt Attacks](../ch05/ch05_3_4_defenses_against_prompt_attacks.md)) |
| **Orchestration** | Needs durable state, retries, and resumption ([AI Pipeline Orchestration](ch10_3_ai_pipeline_orchestration.md)) |

### Worked example: errors compound

If each of 5 sequential steps succeeds 95% of the time and failures are independent, the whole chain succeeds 0.95⁵ ≈ **77%** of the time (illustrative). Longer chains need verification between steps, retries with limits, and checkpoints.

## Controlling an agent

1. **Set a maximum number of steps** and a time and cost budget.
2. **Validate tool inputs and outputs** against schemas.
3. **Detect loops**: repeated identical actions, no progress.
4. **Use checkpoints** so a failed run can resume rather than restart.
5. **Escalate** to a human or a simpler fallback when confidence is low or budgets are exhausted.
6. **Keep a human-checked evaluation set** of tasks and track success rate, cost, and latency over time ([Day 105: Agent evals](../../days/day99_day105/day105.md)).

## Where agents plug into the pipeline

Agent behavior typically sits **inside the context-and-model stage** of the pipeline: the agent loop calls the router and gateway for each model call ([Step 3. Add Model Router and Gateway](ch10_1_3_step_3_add_model_router_and_gateway.md)), benefits from caches ([Step 4. Reduce Latency with Caches](ch10_1_4_step_4_reduce_latency_with_caches.md)), and every input, output, and action still passes through guardrails ([Step 2. Put in Guardrails](ch10_1_2_step_2_put_in_guardrails.md)).

## Takeaways

- Agent patterns add loops, planning, reflection, parallelism, and write actions for tasks that need dynamic decisions.
- Start with the simplest workable pattern; reserve multi-agent designs for cases that truly need them.
- Write actions need least privilege, approvals, idempotency, sandboxing, audit logs, and budgets.
- Agents multiply latency, cost, and error risk; evaluate trajectories and trace every step.

## Self-check questions

1. Why prefer a fixed workflow to an open-ended agent when both work?
2. List four controls for write actions.
3. Five steps each succeed 90% of the time. What is the chain success rate under independence?

## Hands-on tie-in with this roadmap

- [Day 94: Workflow patterns](../../days/day92_day98/day94.md): chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer.
- [Day 109: Human-in-the-loop](../../days/day106_day112/day109.md): approval gates for risky actions.
- [Day 112: Multi-agent patterns](../../days/day106_day112/day112.md): supervisor, handoffs, and when it is not worth it.

Next: [Monitoring and Observability](ch10_2_monitoring_and_observability.md)

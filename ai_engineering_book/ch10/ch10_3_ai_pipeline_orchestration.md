# 10.3 AI Pipeline Orchestration

[Book index](../../ai_engineering_book.md) · Previous: [Drift Detection](ch10_2_3_drift_detection.md) · Next: [User Feedback](ch10_4_user_feedback.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand how to define, run, and manage the multi-step pipelines that make up an AI application, and what to look for in orchestration tools.

Figures are illustrative arithmetic.

## What orchestration is

An AI application chains many steps: guardrail checks, retrieval, prompt assembly, model calls, tool calls, parsing, validation, and post-processing. **Orchestration** is the layer that **defines the order and dependencies of these steps, runs them, and handles what happens when things go wrong**.

```
        +--> retrieve docs --+
input --+                    +--> assemble prompt --> model --> validate --> output
        +--> load memory ----+                                     |
                                                      (invalid) retry / repair / fallback
```

Steps that do not depend on each other (retrieval and memory loading here) can run in parallel; dependent steps must wait.

## What an orchestrator handles

| Concern | What it means |
|---------|---------------|
| **Control flow** | Sequences, branches (if this, then that), loops, parallel fan-out and fan-in |
| **Data passing** | Moving outputs of one step to inputs of the next, with clear types |
| **Error handling** | Timeouts, retries with backoff, fallbacks, circuit breakers |
| **State** | Keeping track of progress for long-running or multi-turn work |
| **Durability and resumption** | Resuming from a checkpoint after a crash instead of restarting |
| **Concurrency** | Running independent steps in parallel to cut latency |
| **Configuration** | Prompts, model choices, and thresholds kept separate from code, with versions |
| **Observability** | Emitting traces and metrics for every step ([Logs and Traces](ch10_2_2_logs_and_traces.md)) |
| **Testing** | Running the pipeline, or parts of it, on evaluation data |
| **Deployment** | Packaging and scaling the pipeline as a service |

### Retries and backoff

Transient failures (rate limits, brief outages) are common. **Exponential backoff** waits longer after each failure, for example 1, 2, 4, then 8 seconds, for a total of 15 seconds across four retries. Add **random jitter** so many clients do not retry in lockstep, cap the number of attempts, and only retry operations that are **idempotent** or protected by an idempotency key ([Day 13: Streaming & errors](../../days/day8_day14/day13.md)).

## Patterns of pipeline

| Pattern | Description | Use |
|---------|-------------|-----|
| **Linear chain** | Steps run one after another | Simple workflows |
| **Parallel branches** | Independent steps run together, then merge | Retrieval from several sources |
| **Conditional routing** | A step chooses the next path | Route by intent or confidence |
| **Loop** | Repeat until a condition (with limits) | Agent loops, refine-until-valid |
| **Graph or state machine** | Nodes and edges with explicit state and transitions | Complex agents and workflows ([Day 98: LangGraph](../../days/day92_day98/day98.md)) |
| **Event-driven or queue-based** | Steps triggered by messages, processed by workers | Batch and long-running jobs ([Day 125: Background work](../../days/day120_day126/day125.md)) |

## Code-first versus workflow tools

| Approach | Strengths | Weaknesses |
|----------|-----------|------------|
| **Plain code** (functions you call in order) | Simple, transparent, fully testable, no new dependency | You write retries, state, and tracing yourself |
| **Orchestration frameworks and libraries** | Built-in graphs, state, retries, tracing hooks | Abstraction overhead, framework lock-in, fast-changing APIs |
| **Workflow engines and job schedulers** | Durable execution, scheduling, large-scale batch | More infrastructure to run; steeper setup |
| **Visual or low-code builders** | Fast prototyping, accessible to non-engineers | Hard to test, version, and review at scale |

Practical guidance: **start with plain code**, and adopt a framework when you feel real pain (complex state, resumption, parallelism, many pipelines). Keep business logic and prompts **portable** so that a framework can be swapped ([Day 104: Review](../../days/day99_day105/day104.md)).

## Choosing an orchestration tool: questions to ask

1. **Does it fit my pipeline shape** (linear, graph, event-driven, batch)?
2. **How does it handle state, checkpoints, and resumption?**
3. **What are the retry, timeout, and error semantics?**
4. **Can I trace every step** and export to my observability stack?
5. **How do I test parts of it** and run it on an evaluation set?
6. **How are prompts and configuration versioned?**
7. **What does it add in latency and operational burden?**
8. **How mature and maintained is it**, and how easy is it to leave?
9. **Does it respect my security needs**: secrets handling, network access, data residency?

## Reliability considerations

### Errors compound

If each of 5 sequential steps succeeds 95% of the time (independent failures), the pipeline succeeds about 0.95⁵ ≈ **77%** of the time. Mitigate with validation between steps, targeted retries, fallbacks, and checkpointing, rather than rerunning everything ([Step 5. Add Agent Patterns](ch10_1_5_step_5_add_agent_patterns.md)).

### Timeouts and budgets

Set a timeout per step and an overall deadline, plus limits on retries, loop iterations, tokens, and spend. A pipeline without limits can run up cost or hang.

### Idempotency and side effects

Steps that change external state (send, write, charge) must be safe to retry or must be guarded by approvals and idempotency keys.

### Graceful degradation

Define what the pipeline does when a component is down: skip optional steps (for example reranking), use a cached or simpler answer, or return a clear message. Test these paths.

## Versioning and change management

A pipeline is a bundle of code, prompts, models, indexes, and thresholds. Version them **together**, deploy changes behind **evaluation gates**, and release gradually with monitoring and a rollback path ([Day 131: Regression testing](../../days/day127_day133/day131.md), [Day 139: Governance](../../days/day134_day140/day139.md)).

## Testing orchestrated pipelines

- **Unit tests** for each step with fixtures.
- **Component evaluations** (retrieval quality, guardrail precision and recall) ([Step 1. Evaluate All Components in a System](../ch04/ch04_3_1_step_1_evaluate_all_components_in_a_system.md)).
- **End-to-end evaluation** on an evaluation set.
- **Failure injection**: simulate timeouts, malformed model output, and tool errors, and confirm the fallbacks work.
- **Load tests** to find bottlenecks and concurrency limits ([Day 133: Load testing](../../days/day127_day133/day133.md)).

## Takeaways

- Orchestration defines step order and dependencies, passes data, handles errors and state, runs independent steps in parallel, and emits traces.
- Start with plain code; adopt frameworks or workflow engines when state, durability, or scale demand it, and keep prompts and logic portable.
- Chain reliability falls with length, so validate between steps, bound retries and budgets, checkpoint, and degrade gracefully.
- Version code, prompts, models, and indexes together, and gate releases on evaluation.

## Self-check questions

1. Which steps in a RAG pipeline can run in parallel, and why?
2. What does exponential backoff with jitter protect against?
3. List four questions to ask when choosing an orchestration framework.
4. Why must retried steps be idempotent?

## Hands-on tie-in with this roadmap

- [Day 121: Production architecture](../../days/day120_day126/day121.md): gateway, queues, workers, caches, routing, and fallbacks.
- [Day 122: Robust API layer](../../days/day120_day126/day122.md): async, streaming, timeouts, and idempotency.
- [Day 125: Background work](../../days/day120_day126/day125.md): queues, batch APIs, and async jobs with retries.
- [Day 98: LangGraph](../../days/day92_day98/day98.md): a graph-based orchestration of an agent.

Next: [User Feedback](ch10_4_user_feedback.md)

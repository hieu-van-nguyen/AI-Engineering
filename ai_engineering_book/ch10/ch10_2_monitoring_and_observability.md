# 10.2 Monitoring and Observability

[Book index](../../ai_engineering_book.md) · Previous: [Step 5. Add Agent Patterns](ch10_1_5_step_5_add_agent_patterns.md) · Next: [Metrics](ch10_2_1_metrics.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Evaluation before launch tells you how the system *might* behave. **Monitoring** tells you how it *is* behaving in production, and **observability** is the ability to understand why from the data the system emits. AI systems need both more than ordinary software does, because their failures are often **silent**: the system returns a well-formed, confident, wrong answer, with no error code to alert on.

## Monitoring versus observability

| | Monitoring | Observability |
|--|-----------|---------------|
| Question | "Is something wrong?" | "Why is it wrong, and where?" |
| Mechanism | Tracked metrics, thresholds, alerts | Rich logs and traces you can query after the fact, including for questions you did not plan for |
| Output | Dashboards and alerts | Ability to debug a specific bad request |

You want both: metrics tell you something changed; traces and logs tell you which component and which inputs caused it.

## What is different about AI systems

| Difference | Consequence |
|------------|-------------|
| **Failures are semantic**, not exceptions | Need quality metrics and sampled review, not just error rates |
| **Inputs are open-ended** | New topics and phrasing appear constantly (drift) |
| **Many components** | Retrieval, prompts, models, tools, guardrails each can fail |
| **Non-determinism** | The same input may yield different outputs; track distributions, not single cases |
| **Dependencies change under you** | Provider models and versions can change behavior |
| **Cost is per token** | Spend is a first-class operational metric |
| **Sensitive data in the loop** | Logging itself creates privacy and security duties |

## The three pillars

```
Metrics  -> numbers over time, for alerting and trends          (what is happening)
Logs     -> records of events, for detail                       (what happened)
Traces   -> the path of one request through every component     (where and why)
```

Plus **drift detection**, which compares today's inputs and outputs with a baseline to catch slow changes that no single metric flags.

## What this section covers

| Topic | Question |
|-------|----------|
| [Metrics](ch10_2_1_metrics.md) | What should you measure and alert on? |
| [Logs and Traces](ch10_2_2_logs_and_traces.md) | What should you record to make failures debuggable, and how do you do it safely? |
| [Drift Detection](ch10_2_3_drift_detection.md) | How do you notice that inputs, outputs, or behavior have shifted? |

## Link to evaluation

Monitoring closes the loop with evaluation: failures found in production become new evaluation cases, and evaluation metrics are re-computed on sampled production traffic ([Step 3. Define Evaluation Methods and Data](../ch04/ch04_3_3_step_3_define_evaluation_methods_and_data.md), [Maintenance](../ch01/ch01_6_4_maintenance.md)).

## Self-check questions

1. Why are AI failures often silent, and what does that imply for monitoring?
2. What is the difference between monitoring and observability?

## Hands-on tie-in with this roadmap

- [Day 128: Tracing & logging](../../days/day127_day133/day128.md): OpenTelemetry or Langfuse, structured logs, PII scrubbing.
- [Day 129: Metrics & SLOs](../../days/day127_day133/day129.md): TTFT, total latency, error rate, token usage, cost, and SLOs.
- [Day 130: Online evaluation](../../days/day127_day133/day130.md): scoring sampled production traces.

Next: [Metrics](ch10_2_1_metrics.md)

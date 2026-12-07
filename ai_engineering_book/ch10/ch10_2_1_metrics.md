# 10.2.1 Metrics

[Book index](../../ai_engineering_book.md) · [Monitoring and observability](ch10_2_monitoring_and_observability.md) · Previous: [Monitoring and Observability](ch10_2_monitoring_and_observability.md) · Next: [Logs and Traces](ch10_2_2_logs_and_traces.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Choose a small, useful set of metrics that tell you about quality, safety, latency, cost, and system health, with alerts that matter.

Figures are illustrative arithmetic.

## Principles

1. **Start from what you care about**: user outcomes, safety, cost, reliability. Then pick metrics that reflect them.
2. **Break metrics down** by route, model, prompt version, user segment, language, and feature, so a bad slice cannot hide in an average.
3. **Use percentiles** for latency, not averages ([Inference Performance Metrics](../ch09/ch09_1_2_inference_performance_metrics.md)).
4. **Tie metrics to targets (SLOs)** and alert on SLO violations, not on every wiggle.
5. **Prefer few, well-understood metrics** over a wall of charts.

## Categories

### Quality and behavior metrics

Quality is the hardest to measure online. Combine several imperfect signals:

| Signal | How |
|--------|-----|
| **Automated format checks** | Rate of valid JSON, schema pass rate, citation present |
| **Rule-based metrics** | Answer length, refusal rate, "I don't know" rate, language match |
| **Grounding and faithfulness** | Share of answers supported by retrieved sources (judge or checker) |
| **Judge-model scores on sampled traffic** | Rubric scores calibrated against human labels ([AI as a Judge](../ch03/ch03_4_ai_as_a_judge.md)) |
| **Human review of samples** | Regular small samples, scored against the guideline ([Step 2. Create an Evaluation Guideline](../ch04/ch04_3_2_step_2_create_an_evaluation_guideline.md)) |
| **User feedback signals** | Thumbs, edits, regenerations, abandonment ([User Feedback](ch10_4_user_feedback.md)) |
| **Task success** | For agents: completion rate and trajectory correctness |

### Safety and security metrics

- Guardrail trigger rates (input blocks, output blocks), and their trends.
- Detected injection or jailbreak attempts (counts, not content).
- Personal-data detections in inputs and outputs.
- Policy-violation reports and escalation counts.
- A sudden drop in blocks can mean a broken guardrail as much as less abuse.

### Latency metrics

TTFT, TPOT, and total latency (p50, p95, p99), by route and model ([Cost and Latency](../ch04/ch04_1_4_cost_and_latency.md)). Include **per-component latency** (retrieval, guardrails, model, tools) so you can see where time goes ([Logs and Traces](ch10_2_2_logs_and_traces.md)).

### Cost and usage metrics

| Metric | Why |
|--------|-----|
| **Input and output tokens** per request, by route | Cost driver |
| **Cost per request**, **per user**, **per feature**, **per team** | Budgeting and accountability |
| **Cache hit rate** and savings ([Step 4. Reduce Latency with Caches](ch10_1_4_step_4_reduce_latency_with_caches.md)) | Verify caches pay off |
| **Calls per task** (agents) | Detect runaway loops |
| **Spend versus budget** | Alert before overspend |

### Reliability and system metrics

- **Error rate** (timeouts, rate-limit responses, provider errors), by dependency.
- **Retry and fallback rates** ([Step 3. Add Model Router and Gateway](ch10_1_3_step_3_add_model_router_and_gateway.md)).
- **Queue depth**, **concurrency**, **throughput** (requests and tokens per second).
- **Accelerator utilization and memory** for self-hosted models.
- **Retrieval health:** empty-result rate, index freshness, hit quality on a canary set.

## Service level objectives and error budgets

An **SLO** is a target over a window, for example "99.5% of requests succeed and 95% of requests have TTFT under a stated threshold over 30 days".

### Worked example: error budget

With 1,000,000 requests in the window and a 99.5% success target, the **error budget** is 0.5% = **5,000 failed requests**. If half the budget is gone in the first week, slow down risky changes and investigate. (Illustrative figures.)

For AI systems, define SLOs for **quality too**: for example, "judge-scored groundedness at or above a threshold on sampled traffic".

## Alerting

- **Alert on symptoms users feel** (SLO burn, quality drop, safety spike), not on every internal blip.
- **Set thresholds from data**; avoid alert fatigue by tuning noisy alerts.
- **Attach a runbook** to each alert: what it means and what to do ([Day 168: Reliability](../../days/day162_day168/day168.md)).
- **Different severities**: page for outages and safety incidents, ticket for slow trends.
- **Version annotations**: mark deployments and prompt or model changes on charts so you can correlate changes.

## Sampling for online evaluation

Scoring every request with a judge model is costly. Sample instead.

Example: sampling 1% of 100,000 daily requests gives 1,000 traces per day to score. Oversample **rare or risky slices** (new features, low-confidence answers, guardrail triggers, negative feedback) so they are not drowned out ([Day 130: Online evaluation](../../days/day127_day133/day130.md)).

## Dashboards

A practical layout:

1. **Overview:** requests, errors, latency percentiles, cost, quality score, safety triggers.
2. **By route or model:** the same metrics split by path.
3. **Quality and feedback:** judge scores, human review results, feedback rates.
4. **Cost:** tokens and spend by feature and team.
5. **Dependencies:** provider error and latency, retrieval health, cache hit rates.

## Metric pitfalls

- Averaging away a failing slice.
- Treating a high thumbs-up rate as quality when few users vote ([Feedback Limitations](ch10_4_3_feedback_limitations.md)).
- Judge scores that drift because the judge model changed.
- Counting a blocked request as a success.
- Collecting metrics that nobody reviews.

## Takeaways

- Track quality, safety, latency, cost, and reliability, broken down by route, model, prompt version, and segment.
- Define SLOs, including for quality, and alert on SLO burn with a runbook.
- Sample traffic for judge and human scoring, oversampling risky slices.
- Beware averages, sparse feedback, and changing judges.

## Self-check questions

1. Compute the error budget for 2,000,000 requests at a 99.9% success target.
2. Why break latency down per component?
3. What could a sudden drop in guardrail block rate mean?

## Hands-on tie-in with this roadmap

- [Day 129: Metrics & SLOs](../../days/day127_day133/day129.md): dashboard with TTFT, error rate, tokens, cost, and SLOs.
- [Day 130: Online evaluation](../../days/day127_day133/day130.md): scheduled scoring of sampled traces.
- [Day 165: Observability](../../days/day162_day168/day165.md): dashboards, alerts, and cost tracking for the capstone.

Next: [Logs and Traces](ch10_2_2_logs_and_traces.md)

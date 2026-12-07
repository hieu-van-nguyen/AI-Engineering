# 10.2.3 Drift Detection

[Book index](../../ai_engineering_book.md) · [Monitoring and observability](ch10_2_monitoring_and_observability.md) · Previous: [Logs and Traces](ch10_2_2_logs_and_traces.md) · Next: [AI Pipeline Orchestration](ch10_3_ai_pipeline_orchestration.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Notice when inputs, outputs, or the system's behavior have changed over time, before users complain.

Figures are illustrative arithmetic, and the thresholds mentioned are common rules of thumb, not standards.

## What drift is

A system that was good at launch can degrade without any code change, because something around it shifts. **Drift** is any change over time in the data or behavior the system relies on ([Maintenance](../ch01/ch01_6_4_maintenance.md)).

## Kinds of drift

| Kind | What changes | Example |
|------|--------------|---------|
| **Input (data) drift** | The distribution of user inputs | New product launches, new slang, new languages, seasonal topics, longer queries |
| **Output drift** | The distribution of model outputs | Responses get longer, refusal rate rises, format changes |
| **Concept drift** | The meaning of "correct" | Policies, prices, or regulations change, so old answers become wrong |
| **Model drift (provider changes)** | The model behind an API | A provider updates or retires a model version; the same prompt behaves differently |
| **Prompt and pipeline drift** | Your own changes | Prompt edits, retrieval changes, new tools, guardrail updates |
| **Knowledge drift** | The documents and data behind retrieval | Stale or restructured documents; index out of date |
| **User behavior drift** | How people use the product | Users learn to ask differently once they see what works |
| **Evaluation drift** | The judge or test data | Judge model updated; eval set no longer matches traffic |

Because inputs are open-ended text, drift is the rule rather than the exception.

## What to compare

Choose a **reference window** (for example, the first weeks after a verified launch) and a **current window**, then compare distributions of:

| Quantity | Examples |
|----------|----------|
| **Simple input features** | Length, language, number of turns, presence of code or links |
| **Topic or intent mix** | Share of each category from a classifier or clustering |
| **Embedding distribution** | Shift in the cloud of query embeddings |
| **Retrieval behavior** | Score distributions, empty-result rate, source mix |
| **Output features** | Length, refusal rate, citation rate, format validity |
| **Quality signals** | Judge scores, feedback rates, human review results |
| **Cost and latency** | Tokens per request, route mix, p95 latency |

## Measuring a shift: the population stability index

One common way to compare category shares is the **population stability index (PSI)**: sum over categories of (current share − reference share) × ln(current share ÷ reference share).

### Worked example

Reference intent mix: 50% billing, 30% shipping, 20% returns.

**Mild shift.** Current: 40%, 30%, 30%.
PSI = (0.4 − 0.5) ln(0.4/0.5) + 0 + (0.3 − 0.2) ln(0.3/0.2) = 0.0223 + 0.0405 ≈ **0.063**.

**Large shift.** Current: 20%, 30%, 50%.
PSI = (0.2 − 0.5) ln(0.2/0.5) + 0 + (0.5 − 0.2) ln(0.5/0.2) = 0.2749 + 0.2749 ≈ **0.55**.

A common rule of thumb treats values below about 0.1 as small, 0.1 to 0.25 as moderate, and above about 0.25 as large, but thresholds should be set from your own history. (Illustrative figures.) Other tools include divergence measures between distributions, statistical tests on numeric features, and distance between embedding clusters.

## Detecting drift in practice

1. **Log the features** you will compare ([Logs and Traces](ch10_2_2_logs_and_traces.md)), with privacy rules applied.
2. **Compute distributions per window** (daily or weekly) and compare to the reference.
3. **Alert on large or sustained shifts**, not single noisy days; use seasonality-aware baselines if traffic is cyclical.
4. **Slice the analysis** (by language, region, route, feature), since drift often hits one slice.
5. **Cluster recent queries** and look for new clusters that were not in the reference; read examples from them.
6. **Run a fixed canary set** (a small, versioned set of test prompts) on a schedule against the live stack, so provider or pipeline changes show up as score changes ([Day 131: Regression testing](../../days/day127_day133/day131.md)).
7. **Track versions** of models, prompts, and indexes alongside metrics, so change points can be explained.

## Responding to drift

| Finding | Typical response |
|---------|------------------|
| New topics not covered | Add retrieval sources, examples, and evaluation cases; update prompts |
| Quality drop after a provider change | Pin versions where possible; re-run evaluation; adjust prompts; plan migrations |
| Stale knowledge | Refresh or re-index data; add freshness checks |
| Routing mix changed | Retrain or retune the router ([Step 3. Add Model Router and Gateway](ch10_1_3_step_3_add_model_router_and_gateway.md)) |
| Guardrail miss rates rising | Update classifiers and rules with new examples |
| Judge drift | Recalibrate the judge against fresh human labels ([Limitations of AI as a Judge](../ch03/ch03_4_3_limitations_of_ai_as_a_judge.md)) |
| Real change in user needs | Revisit product scope and evaluation criteria |

Not every shift is a problem: a change in input mix may be harmless if quality holds. Treat drift alerts as prompts to **investigate**, then confirm with quality metrics.

## Keeping the evaluation set honest

Refresh evaluation data with recent production examples, including new failures, so that the test set keeps representing real traffic ([Step 3. Define Evaluation Methods and Data](../ch04/ch04_3_3_step_3_define_evaluation_methods_and_data.md)). Retire cases that no longer apply, and version the set so scores remain comparable.

## Takeaways

- Drift comes from inputs, outputs, concepts, provider models, your own changes, knowledge, user behavior, and evaluation itself.
- Compare current distributions with a reference window using simple features, topic mix, embeddings, retrieval behavior, and quality signals; PSI is one simple measure.
- Run a canary evaluation set on a schedule, track versions, and slice by segment.
- Treat alerts as reasons to investigate, and keep evaluation data current.

## Self-check questions

1. Name five kinds of drift and give an example of each.
2. Compute PSI for a reference of 60% and 40% and a current mix of 50% and 50%.
3. Why does a canary set catch provider-side model changes?

## Hands-on tie-in with this roadmap

- [Day 131: Regression testing](../../days/day127_day133/day131.md): versioned datasets and CI gating for prompt and model changes.
- [Day 130: Online evaluation](../../days/day127_day133/day130.md): sample production traffic and score it on a schedule.
- [Day 139: Governance](../../days/day134_day140/day139.md): prompt and model versioning with audit logs.

Next: [AI Pipeline Orchestration](ch10_3_ai_pipeline_orchestration.md)

# 1.3.2 Setting Expectations

[Book index](../../ai_engineering_book.md) · [Planning overview](ch01_6_planning_ai_applications.md) · Previous: [Use Case Evaluation](ch01_6_1_use_case_evaluation.md) · Next: [Milestone Planning](ch01_6_3_milestone_planning.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Turn "make it good" into measurable targets and agree on them with stakeholders before building.

## Tie metrics to a business outcome

A model metric alone is not a goal. Link each technical metric to something the business cares about.

| Business goal | Example product metric | Technical metrics that feed it |
|---------------|------------------------|--------------------------------|
| Lower support cost | Share of conversations resolved without a human | Answer accuracy, groundedness, escalation quality |
| Faster work | Time saved per task | Draft acceptance rate, edit distance |
| Better conversion | Click or purchase rate | Relevance of recommendations |
| Higher trust | Complaint and error rate | Hallucination rate, policy violations |

Write these down as numbers and thresholds, for example "accuracy on the evaluation set at or above X, p95 latency under Y seconds, cost per request under Z". Choose X, Y, and Z from your own needs, not from other people's benchmarks.

## The dimensions to set targets for

1. **Quality.** Task-specific accuracy, faithfulness, safety, tone. Define how it is measured and on what data.
2. **Latency.** Time to first token, total response time, and any real-time constraint. Streaming can make a slow response feel faster.
3. **Cost.** Cost per request or per user, including model calls, retrieval, and infrastructure. Check current provider pricing when you estimate.
4. **Reliability.** Availability, error handling, behavior under rate limits.
5. **Safety and compliance.** What the system must never do, and how you check it.
6. **Interpretability and traceability.** Can you show sources or explain results when users or auditors ask?

## Define "useful enough"

- There is usually a **usefulness threshold**: below it users abandon the feature, above it they rely on it. Find it with users, not by guessing.
- Perfection is rarely required, but the **cost of errors** decides how close you must get. A wrong movie suggestion is cheap; a wrong medication instruction is not.
- Pick a **baseline**: the current manual process, a rule-based system, or a simple prompt. The new system must beat it.

## Communicate the nature of the work

- Demos can be built fast, but the final stretch toward production quality takes a disproportionate amount of time. Say so up front.
- Outputs are probabilistic: expect variation and some failures; plan for them in the design.
- Progress is measured on an evaluation set, not by anecdotes. Agree on that set early.

## Takeaways

- Define success as numbers across quality, latency, cost, and safety, linked to a business outcome.
- Use a baseline and a usefulness threshold to judge progress.
- Warn stakeholders that the first version comes quickly and the last mile does not.

## Self-check questions

1. Write one metric that connects a technical measure to a business goal.
2. Why might p95 latency matter more than average latency?
3. What is a baseline, and what can serve as one for a new feature?

## Hands-on tie-in with this roadmap

- [Day 24: Dataset for evals](../../days/day22_day28/day24.md): a labeled set makes targets measurable.
- [Day 25: Eval harness v1](../../days/day22_day28/day25.md): record the baseline score.
- [Day 132: Cost engineering](../../days/day127_day133/day132.md): model cost per request and the levers to lower it.

Next: [Milestone Planning](ch01_6_3_milestone_planning.md)

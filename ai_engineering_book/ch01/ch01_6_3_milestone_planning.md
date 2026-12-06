# 1.3.3 Milestone Planning

[Book index](../../ai_engineering_book.md) · [Planning overview](ch01_6_planning_ai_applications.md) · Previous: [Setting Expectations](ch01_6_2_setting_expectations.md) · Next: [Maintenance](ch01_6_4_maintenance.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Break the project into stages with clear exit criteria, so progress is visible and risk is retired early.

## Principles

- **Measure first, then improve.** Without a baseline and an evaluation set, you cannot tell whether a change helped.
- **Start simple.** Begin with the cheapest technique (prompting a hosted model) and add retrieval, finetuning, or custom infrastructure only when evidence shows a need.
- **Ship to real users early** in a limited, safe way; real inputs expose cases no one imagined.
- **Retire the biggest risks first:** data access, quality on hard cases, cost, and safety.

## A typical staged plan

| Stage | Focus | Exit criteria (examples) |
|-------|-------|---------------------------|
| 0. Scoping | Use case, roles of AI and humans, success metrics | Written spec; baseline defined |
| 1. Prototype | Prompt a hosted model end to end on sample inputs | Works on a handful of realistic examples; known failure list |
| 2. Evaluation | Build a labeled set and an eval harness | Baseline score recorded; eval runs automatically |
| 3. Improve | One change at a time: prompts, context, retrieval, model choice, then finetuning if needed | Targets met on the eval set; each change logged with results |
| 4. Limited release | Internal users or a small group, with human review | Real-usage metrics; incident and feedback review |
| 5. Wider rollout | Gradual expansion, monitoring, cost controls | Targets hold at scale; rollback plan tested |
| 6. Operate | Monitoring, feedback loops, scheduled re-evaluation | Ownership assigned; maintenance cadence running |

Use these as a template and adjust the number of stages and exit criteria to your risk level.

## Planning for what is easy to forget

- **Evaluation data and effort.** Budget time to create and maintain test sets and rubrics.
- **Feedback loop.** Decide how user feedback is collected, reviewed, and turned into improvements.
- **Data and legal work.** Permissions, privacy review, and security review often take longer than coding.
- **Infrastructure and cost.** Rate limits, quotas, caching, and spending caps.
- **Fallbacks.** What happens when the model fails, is slow, or is unavailable.

## Build vs buy at milestone boundaries

Re-decide at each stage. A hosted API is the fast start; self-hosting or finetuning may become worthwhile when volume, privacy, latency, or cost demands it. Record the decision and the evidence for it.

## Takeaways

- Plan in stages with exit criteria, and revisit scope at each one.
- Evaluation and a baseline come before optimization.
- Get to a small real-user release early; expand as evidence accumulates.

## Self-check questions

1. Why build the evaluation set before trying to improve the system?
2. Name three tasks teams often forget to budget for.
3. What evidence would justify moving from prompting to finetuning?

## Hands-on tie-in with this roadmap

- [Day 22: Project design](../../days/day22_day28/day22.md) through [Day 29: README + demo](../../days/day29_day35/day29.md): Project 1 follows this staged path in miniature.
- [Day 26: Iterate](../../days/day22_day28/day26.md): change one thing at a time and record the result.
- [Day 154: Eval-first plan](../../days/day148_day154/day154.md): golden dataset and thresholds before building.

Next: [Maintenance](ch01_6_4_maintenance.md)

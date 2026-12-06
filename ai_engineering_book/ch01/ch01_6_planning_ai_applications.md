# 1.3 Planning AI Applications

[Book index](../../ai_engineering_book.md) · Previous: [Workflow Automation](ch01_5_8_workflow_automation.md) · Next: [Use Case Evaluation](ch01_6_1_use_case_evaluation.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Building an AI demo is quick; turning it into a product that earns its keep is not. Planning means deciding **whether** to build, **what success looks like**, **how to get there in steps**, and **how to keep it working** after launch. Skipping this leads to impressive prototypes that never ship, or products nobody needs.

## The four planning steps

| Step | Question it answers | Output |
|------|---------------------|--------|
| [Use Case Evaluation](ch01_6_1_use_case_evaluation.md) | Why build this, and is it worth it? | A justified decision with a role for AI and for humans |
| [Setting Expectations](ch01_6_2_setting_expectations.md) | What does "good enough" mean? | Measurable targets for quality, latency, and cost |
| [Milestone Planning](ch01_6_3_milestone_planning.md) | How do we get there in steps? | A staged plan with exit criteria |
| [Maintenance](ch01_6_4_maintenance.md) | How do we keep it good over time? | An ownership and monitoring plan |

## How the steps connect

```
Use case evaluation  ->  Setting expectations  ->  Milestone planning  ->  Maintenance
 (worth building?)        (what is success?)         (how to get there)      (how to keep it)
        ^                                                                        |
        +------------------ revisit when models, users, or costs change ---------+
```

Planning is a loop, not a one-time document. The model market, your users, and your costs all change, so assumptions need re-checking.

## Common planning mistakes

- Starting from "we should use AI" instead of a problem.
- Treating a good demo as proof of a good product.
- Having no baseline to compare against, so progress cannot be measured.
- Not budgeting for evaluation, monitoring, and upkeep.

## Self-check questions

1. Name the four planning steps in order.
2. Why is planning a loop and not a one-time exercise?
3. What is wrong with starting a project from "we should use AI"?

## Hands-on tie-in with this roadmap

- [Day 22: Project design](../../days/day22_day28/day22.md): a one-page spec is a miniature plan.
- [Day 154: Eval-first plan](../../days/day148_day154/day154.md): define metrics and thresholds before building.

Next: [Use Case Evaluation](ch01_6_1_use_case_evaluation.md)

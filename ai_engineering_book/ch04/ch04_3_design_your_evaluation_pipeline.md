# 4.3 Design Your Evaluation Pipeline

[Book index](../../ai_engineering_book.md) · Previous: [Navigating Public Benchmarks](ch04_2_3_navigating_public_benchmarks.md) · Next: [Step 1. Evaluate All Components in a System](ch04_3_1_step_1_evaluate_all_components_in_a_system.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Choosing a model is one decision; **knowing whether your whole application works** is a continuing need. A reliable **evaluation pipeline** lets you compare changes, catch regressions, and decide with evidence. It must be designed deliberately, because a poor pipeline gives false confidence.

Design it in three steps:

| Step | Question | Output |
|------|----------|--------|
| [Step 1. Evaluate All Components in a System](ch04_3_1_step_1_evaluate_all_components_in_a_system.md) | Which parts of the system can fail, and how do I see each? | Component and end-to-end evaluation plan |
| [Step 2. Create an Evaluation Guideline](ch04_3_2_step_2_create_an_evaluation_guideline.md) | What does "good" and "bad" mean here? | Criteria, rubrics, scoring, thresholds |
| [Step 3. Define Evaluation Methods and Data](ch04_3_3_step_3_define_evaluation_methods_and_data.md) | How will I measure, and on what examples? | Methods per criterion and curated datasets |

```
Components -> Guideline (what good means) -> Methods + Data -> Run, inspect, improve -> repeat
```

## Principles to keep in mind

- **Evaluation-driven development:** define how you will measure before you build, as with test-driven development. See [Milestone Planning](../ch01/ch01_6_3_milestone_planning.md).
- **Mix methods:** exact checks where possible, calibrated judges for subjective quality, human review for calibration and hard cases ([Chapter 3](../ch03/ch03_1_challenges_of_evaluating_foundation_models.md)).
- **Evaluate the evaluation:** check that your pipeline is reliable, consistent, and tied to real outcomes.
- **Make it repeatable and cheap enough to run often,** ideally in CI.
- **Keep it alive:** update with new failures found in production.

## Self-check questions

1. List the three design steps in order.
2. Why must you evaluate the evaluation pipeline itself?

## Hands-on tie-in with this roadmap

- [Day 25: Eval harness v1](../../days/day22_day28/day25.md): a first harness and baseline.
- [Day 88: CI evals](../../days/day85_day91/day88.md): run evaluations on every PR.
- [Day 154: Eval-first plan](../../days/day148_day154/day154.md): an `evals/` skeleton before building.

Next: [Step 1. Evaluate All Components in a System](ch04_3_1_step_1_evaluate_all_components_in_a_system.md)

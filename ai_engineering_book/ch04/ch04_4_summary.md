# 4.4 Summary

[Book index](../../ai_engineering_book.md) · Previous: [Step 3. Define Evaluation Methods and Data](ch04_3_3_step_3_define_evaluation_methods_and_data.md) · Next: [Chapter 5: Introduction to Prompting](../ch05/ch05_1_introduction_to_prompting.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Chapter 4 in one paragraph

Evaluating an AI system starts with choosing criteria that match the application: domain-specific capability, generation quality (especially factual consistency and safety), instruction following, and cost and latency. Those criteria drive model selection: filter by hard attributes, score soft attributes on your own data, decide between hosted APIs and self-hosting, and use public benchmarks only to shortlist. Finally, design an evaluation pipeline in three steps: evaluate every component and the whole system, write an evaluation guideline that defines good and bad, and choose methods and data that measure each criterion reliably.

## Recap by section

| Section | Key ideas |
|---------|-----------|
| [Evaluation Criteria](ch04_1_evaluation_criteria.md) | Four families; hard constraints versus soft goals |
| [Domain-Specific Capability](ch04_1_1_domain_specific_capability.md) | Task-shaped tests, functional correctness, cautious use of multiple-choice |
| [Generation Capability](ch04_1_2_generation_capability.md) | Factual consistency and safety matter most; local versus global consistency |
| [Instruction-Following Capability](ch04_1_3_instruction_following_capability.md) | Checkable constraints, checklists, combined-instruction tests |
| [Cost and Latency](ch04_1_4_cost_and_latency.md) | TTFT, TPOT, percentiles, cost per successful task |
| [Model Selection](ch04_2_model_selection.md) | Which model and how you get it |
| [Model Selection Workflow](ch04_2_1_model_selection_workflow.md) | Filter, shortlist, test on your data, decide, re-evaluate |
| [Model Build Versus Buy](ch04_2_2_model_build_versus_buy.md) | Privacy, performance, features, control, total cost, lock-in |
| [Navigating Public Benchmarks](ch04_2_3_navigating_public_benchmarks.md) | Useful for shortlisting; beware contamination, saturation, setup effects |
| [Design Your Evaluation Pipeline](ch04_3_design_your_evaluation_pipeline.md) | Three steps; evaluation-driven development |
| [Step 1. Evaluate All Components in a System](ch04_3_1_step_1_evaluate_all_components_in_a_system.md) | End-to-end plus per-component metrics and traces |
| [Step 2. Create an Evaluation Guideline](ch04_3_2_step_2_create_an_evaluation_guideline.md) | Criteria, scales, examples, thresholds, link to outcomes |
| [Step 3. Define Evaluation Methods and Data](ch04_3_3_step_3_define_evaluation_methods_and_data.md) | Method per criterion, sliced data, held-out set, noise, pipeline validation |

## Ideas to remember

1. Choose criteria from what could go wrong for your users, with hard constraints separated from soft goals.
2. Factual consistency and safety are the generation qualities that separate strong models now.
3. Test instruction following directly, including combinations of instructions.
4. Measure cost and latency with percentiles and per successful task, over the whole system.
5. Filter models on hard attributes, then test finalists on your own data with prompts tuned for each.
6. Choose between API and self-hosting on privacy, performance, features, control, total cost, and lock-in; plan to switch.
7. Use public benchmarks to shortlist and read them critically.
8. Evaluate components as well as the whole system, and keep traces.
9. Write an evaluation guideline with examples and thresholds, and check it against real outcomes.
10. Pick methods per criterion, separate development and test data, judge differences against noise, and validate the pipeline.

## What comes next

Chapter 5 covers prompt engineering: prompt structure, in-context learning, best practices, and defenses against prompt attacks. The evaluation pipeline built here is what lets you tell whether a prompt change helps.

## Self-check questions (whole chapter)

1. For an application of your choice, list the criteria, mark hard constraints, and name a method for each.
2. Outline a model selection process for it, including at least one build-versus-buy consideration.
3. Describe the components of its system and one metric for each.
4. Explain how you would check that your evaluation set and judge can be trusted.

## Hands-on tie-in with this roadmap

- [Day 25: Eval harness v1](../../days/day22_day28/day25.md), [Day 83: Eval tooling](../../days/day78_day84/day83.md), and [Day 88: CI evals](../../days/day85_day91/day88.md): build and automate your pipeline.
- [Day 154: Eval-first plan](../../days/day148_day154/day154.md): plan evaluation before building a larger project.

Next: [Chapter 5: Introduction to Prompting](../ch05/ch05_1_introduction_to_prompting.md)

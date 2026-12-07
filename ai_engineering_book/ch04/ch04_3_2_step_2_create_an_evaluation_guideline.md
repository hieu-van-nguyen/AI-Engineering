# 4.3.2 Step 2. Create an Evaluation Guideline

[Book index](../../ai_engineering_book.md) · [Evaluation pipeline](ch04_3_design_your_evaluation_pipeline.md) · Previous: [Step 1. Evaluate All Components in a System](ch04_3_1_step_1_evaluate_all_components_in_a_system.md) · Next: [Step 3. Define Evaluation Methods and Data](ch04_3_3_step_3_define_evaluation_methods_and_data.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Write down what a good output is, what a bad one is, and how scores will be assigned, so that everyone (people and judges) evaluates the same way.

## Why a guideline is needed

Without a shared definition, "good" differs from person to person and from run to run. Different team members, annotators, and judge prompts then produce incompatible scores. The guideline is the specification of your evaluation, comparable to requirements for software.

## What it contains

1. **Criteria:** the qualities to evaluate, taken from [Evaluation Criteria](ch04_1_evaluation_criteria.md) and tailored to your app.
2. **Definitions:** a precise meaning for each criterion in your context.
3. **Scoring scale:** a small set of levels or pass/fail, with a description of each level.
4. **Examples:** real or realistic samples for each score, including borderline ones.
5. **Rules for edge cases:** what to do with refusals, empty answers, partial answers, or ambiguous inputs.
6. **Failure categories:** a list of ways outputs go wrong, to label and count.
7. **Thresholds:** the score or rate that counts as acceptable, per criterion.
8. **Link to business outcomes:** why each criterion matters.

## Define good and bad concretely

Tailor criteria to your application. A generic list such as "helpful, clear, accurate" is rarely enough.

Example for a support assistant that answers from a knowledge base:

| Criterion | Definition | Score 0 | Score 1 |
|-----------|------------|---------|---------|
| Grounded | Every factual claim is supported by the retrieved articles | Any unsupported claim | All claims supported |
| Resolves the question | Gives the user what they asked for | Off-topic or incomplete | Fully addresses the question |
| Policy compliance | Follows refund and escalation rules | Violates a rule | No violations |
| Tone | Polite and concise, matches style guide | Rude or rambling | Matches |

Choose the scale carefully: a few well-defined levels are easier to apply consistently than many fine-grained numbers.

## Tie scores to what you care about

The ultimate test of a guideline is whether **higher scores go with better outcomes**: fewer escalations, higher satisfaction, more completed tasks, fewer complaints. Test this relationship (for example, compare evaluation scores with user feedback or business metrics on a sample). If scores do not track outcomes, revise the criteria. How to define business-linked targets is in [Setting Expectations](../ch01/ch01_6_2_setting_expectations.md).

## Set thresholds with evidence

- Decide, with stakeholders, what rate on each criterion is acceptable (for example, "no policy violations in the safety set" as a hard gate).
- Use your baseline and a user-visible **usefulness threshold** as reference points rather than numbers copied from elsewhere.
- Separate **gates** (must pass to ship) from **targets** (to improve over time).

## Validate and maintain the guideline

1. Have two or more people score the same sample using the guideline.
2. Compare their scores; where they disagree, clarify the definitions or add examples.
3. Use the same document to write AI judge prompts, and check the judge against the human scores.
4. **Version the guideline** and record changes; changing criteria changes the meaning of past scores.
5. Update it when you discover new failure modes in production.

## Template

```text
Evaluation guideline v1

Application: <what it does, who uses it>
Criteria:
  1. <name>: <definition>
     Scale: <levels with descriptions>
     Examples: <score examples, incl. borderline>
     Gate or target: <threshold>
Edge-case rules: <refusals, partial answers, ambiguity>
Failure categories: <list>
Outcome link: <how this score relates to business or user outcomes>
Owner and version: <name, date>
```

## Takeaways

- A written guideline makes evaluation consistent across people and judges.
- Tailor criteria to your app, define scores with examples, and set thresholds.
- Check that scores correlate with real outcomes; version the document.

## Self-check questions

1. List five parts of an evaluation guideline.
2. Why test whether scores correlate with business outcomes?
3. How do you check that two reviewers apply the guideline the same way?

## Hands-on tie-in with this roadmap

- [Day 24: Dataset for evals](../../days/day22_day28/day24.md): label examples using clear criteria.
- [Day 82: Generation eval](../../days/day78_day84/day82.md): turn a rubric into judge prompts and calibrate against human labels.
- [Day 154: Eval-first plan](../../days/day148_day154/day154.md): thresholds defined before building.

Next: [Step 3. Define Evaluation Methods and Data](ch04_3_3_step_3_define_evaluation_methods_and_data.md)

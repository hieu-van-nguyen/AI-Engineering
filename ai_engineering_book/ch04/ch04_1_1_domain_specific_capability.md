# 4.1.1 Domain-Specific Capability

[Book index](../../ai_engineering_book.md) · [Evaluation criteria](ch04_1_evaluation_criteria.md) · Previous: [Evaluation Criteria](ch04_1_evaluation_criteria.md) · Next: [Generation Capability](ch04_1_2_generation_capability.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Decide how to test whether a model has the knowledge and skills your domain requires.

## What it is

Domain-specific capability is the model's ability to handle the content of your field: a programming language, legal reasoning, medical terminology, financial rules, or your company's own products. A model may be fluent yet lack the facts or reasoning the domain needs (see [Domain-Specific Models](../ch02/ch02_1_2_domain_specific_models.md)).

## How to evaluate it

### Prefer functional correctness when you can
If the domain has checkable results, check them directly (see [Functional Correctness](../ch03/ch03_3_1_functional_correctness.md)):

- Code: run tests.
- SQL: execute the query and compare results.
- Math and structured calculation: compare final answers.
- Extraction and classification: compare with labeled values.

### Use multiple-choice questions with care
Multiple-choice exams are cheap and easy to score, so they are common for knowledge domains (science, law, medicine, general knowledge). They are a useful first filter, but note their limits:

- They test **recognition among options**, not the ability to write a good open-ended answer.
- Scores can change with the order of options, the wording, or the number of examples shown in the prompt.
- Good test-takers can guess or use elimination.
- The same exam may have leaked into training data.

### Build task-shaped tests
Create questions that look like what your users actually ask, in the format they will see, scored by exact match, reference similarity, or a calibrated judge. Have domain experts write or review them.

### Cover the domain deliberately
- List the subtopics, task types, and difficulty levels, and sample from each.
- Include rare but costly cases, such as safety-relevant or regulated scenarios.
- Include **abstention cases**: questions the model should decline or flag when unsure.
- Test with your **private data** where relevant, since public benchmarks cannot cover internal knowledge.

### Non-text domains
For images, audio, structured records, or scientific data, use metrics built for those modalities and domain-specific checks, and involve experts to review failures.

## Interpreting results

- Slice by subtopic and difficulty so you can see where the model is weak.
- If the model lacks facts, consider retrieval; if it lacks style or format, consider finetuning (see [Domain-Specific Models](../ch02/ch02_1_2_domain_specific_models.md) for the escalation ladder, and the finetuning chapter of the book).
- Remember that capability measured on a test is not the same as reliability in production; repeat runs.

## Takeaways

- Test domain capability with tasks resembling real use, checked by exact methods where possible.
- Treat public multiple-choice benchmarks as a filter, not a verdict.
- Cover subtopics, edge cases, and abstention, with expert review.

## Self-check questions

1. Why might a high score on a multiple-choice exam not predict good open-ended answers?
2. Name two ways to check a domain task automatically.
3. Why include "should decline" cases in a domain test set?

## Hands-on tie-in with this roadmap

- [Day 24: Dataset for evals](../../days/day22_day28/day24.md): hand-label realistic domain examples.
- [Day 58: When to fine-tune](../../days/day57_day63/day58.md): decide between prompting, retrieval, and fine-tuning after measuring gaps.

Next: [Generation Capability](ch04_1_2_generation_capability.md)

# 3.3 Exact Evaluation

[Book index](../../ai_engineering_book.md) · Previous: [Perplexity Interpretation and Use Cases](ch03_2_5_perplexity_interpretation_and_use_cases.md) · Next: [Functional Correctness](ch03_3_1_functional_correctness.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

**Exact evaluation** produces an unambiguous result: given the output, the score is determined, with no subjective judgment. Two people (or the same code run twice) get the same answer. This makes it reliable, cheap to run repeatedly, and easy to automate in CI.

It only applies when you can define correctness mechanically.

## Two main families

| Family | Question | Examples |
|--------|----------|----------|
| [Functional correctness](ch03_3_1_functional_correctness.md) | Does the output *work*? | Code passes tests, a query returns the right rows, a plan reaches the goal |
| [Similarity against reference data](ch03_3_2_similarity_measurements_against_reference_data.md) | Does the output *match* a known good answer? | Exact match, fuzzy match, n-gram overlap, embedding similarity |

[Introduction to Embedding](ch03_3_3_introduction_to_embedding.md) covers the vector representations behind semantic similarity, which are also used throughout retrieval and many other evaluations.

## When exact evaluation works best

- Tasks with verifiable outputs: code, math, SQL, extraction, classification, routing.
- Constrained formats: valid JSON, required fields, allowed values.
- Regression testing: the same test set run after every change.

## Where it falls short

- Open-ended tasks (writing, advice, conversation) have many valid answers, so matching a single reference undercounts good outputs.
- Poor or narrow references penalize correct alternatives.
- Passing tests can still hide poor style, security issues, or maintainability problems.

For those cases combine with judges and human review.

## Self-check questions

1. What makes an evaluation "exact"?
2. Give two tasks where exact evaluation fits and two where it does not.
3. Why is exact evaluation good for regression testing?

## Hands-on tie-in with this roadmap

- [Day 25: Eval harness v1](../../days/day22_day28/day25.md): accuracy and exact-match over an eval set.
- [Day 20: Testing LLM code](../../days/day15_day21/day20.md): deterministic tests around LLM code.

Next: [Functional Correctness](ch03_3_1_functional_correctness.md)

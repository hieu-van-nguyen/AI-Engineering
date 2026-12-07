# 3.3.1 Functional Correctness

[Book index](../../ai_engineering_book.md) · [Exact evaluation](ch03_3_exact_evaluation.md) · Previous: [Exact Evaluation](ch03_3_exact_evaluation.md) · Next: [Similarity Measurements Against Reference Data](ch03_3_2_similarity_measurements_against_reference_data.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Evaluate a model by whether its output actually accomplishes the task, checked automatically.

## The idea

Rather than comparing text to a reference, **run or check the output**. If it does what it should, it passes. This is the strongest form of automated evaluation because it measures the goal directly.

## Where it applies

| Task | How correctness is checked |
|------|----------------------------|
| **Code generation** | Run unit tests against the generated function |
| **Text-to-SQL** | Execute the query and compare the result set with the expected one |
| **Math and logic** | Compare the final answer with the known answer (after normalizing format) |
| **Data extraction** | Compare extracted fields with labeled values |
| **API or tool use** | Check that the right call with valid arguments was made, or that the state changed as intended |
| **Game or environment tasks** | Check whether the goal state was reached |
| **Format compliance** | Validate against a schema or regular expression |

## Function-level code benchmarks

A common pattern: a benchmark supplies a function description and hidden unit tests; the model writes the function; the tests decide pass or fail. Larger benchmarks ask the model to resolve real issues in real repositories, where success means the project's own tests pass. Both rely on tests being thorough.

## pass@k

Models are probabilistic, so one attempt is a noisy measure. **pass@k** asks: if the model generates `k` independent attempts for a problem, what is the chance at least one passes?

- In practice you sample `n` attempts per problem (with `n ≥ k`), count how many pass, and use an estimator to get pass@k; many evaluation libraries implement it.
- **pass@1** reflects single-shot reliability; larger `k` shows potential when you can generate several candidates and verify them (see test-time compute in Chapter 2).
- Report `k`, `n`, and sampling settings.

## Building a functional-correctness evaluation

1. Write test cases or checkers **before** you look at model outputs.
2. Cover normal cases, edge cases, and invalid inputs.
3. Normalize outputs where format is not the point (whitespace, casing, number formats).
4. Run untrusted generated code in a **sandbox** with limits on time, memory, network, and file access.
5. Record per-case results so you can inspect failures, not just the total.
6. Repeat runs to measure variance.

## Limits

- **Tests can be weak.** Code can pass thin tests and still be wrong.
- **Only measures what you test.** Readability, efficiency, security, and style need other checks.
- **Not every task is verifiable.** Open-ended tasks have no checker.
- **Environment cost.** Executing tasks safely at scale needs infrastructure.

## Takeaways

- Functional correctness measures whether the output works, which is the most direct signal where available.
- Use pass@k for probabilistic generation, and design strong tests and safe sandboxes.
- Combine with other methods for qualities tests cannot see.

## Self-check questions

1. How would you evaluate a text-to-SQL feature with functional correctness?
2. What does pass@k mean and why use it?
3. Why must generated code be executed in a sandbox?

## Hands-on tie-in with this roadmap

- [Day 25: Eval harness v1](../../days/day22_day28/day25.md): compute accuracy and exact-match automatically.
- [Day 20: Testing LLM code](../../days/day15_day21/day20.md): golden tests and deterministic checks.

Next: [Similarity Measurements Against Reference Data](ch03_3_2_similarity_measurements_against_reference_data.md)

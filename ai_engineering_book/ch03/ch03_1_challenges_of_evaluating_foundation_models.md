# 3.1 Challenges of Evaluating Foundation Models

[Book index](../../ai_engineering_book.md) · Previous: [Chapter 2 Summary](../ch02/ch02_5_summary.md) · Next: [Understanding Language Modeling Metrics](ch03_2_understanding_language_modeling_metrics.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Evaluation decides whether an AI application can be trusted, improved, and shipped. It is also one of the hardest parts of AI engineering. Foundation models make it harder than classic machine learning, and many teams under-invest in it. This chapter covers the main evaluation methods; the next chapter shows how to assemble them into an evaluation pipeline for a real system.

## Why evaluating foundation models is hard

### 1. Open-ended outputs
A classifier returns one label out of a few; you compare it with the right answer. A foundation model can answer a question in thousands of valid ways. There is often no single correct output to compare with, so you need criteria, rubrics, or judges.

### 2. Stronger models are harder to judge
As models get better, their mistakes get subtler. A poor summary is easy to spot; a mostly right answer with one wrong detail is not. Checking a long, expert-level answer may require an expert and significant time. Evaluation becomes more expensive as capability grows.

### 3. Black-box models
For hosted models you usually cannot see the architecture, training data, or exact changes between versions. You can only observe behavior, so you must test behavior directly and repeatedly.

### 4. A very wide range of tasks
A general model can do far more than any one test covers. Public benchmarks sample only some abilities, and a model's score on them may say little about your use case.

### 5. Benchmarks saturate and leak
- **Saturation:** once top models score near the maximum, a benchmark no longer separates them, and new ones are needed.
- **Contamination:** if benchmark questions appeared in training data, scores are inflated. It is hard to prove either way.

### 6. Probabilistic behavior
Outputs vary between runs ([see Chapter 2](../ch02/ch02_4_5_the_probabilistic_nature_of_ai.md)), so a single sample can mislead. Evaluation needs repeated runs and attention to variance.

### 7. Under-investment
Building a demo is exciting; building evaluation is slow, unglamorous work. Many teams ship with anecdotal checks and then struggle to know whether a change helped. Evaluation tooling and practice are younger than modeling tooling.

## What this implies

- Treat evaluation as a core engineering activity from day one, not a final check.
- Use **several methods together**; no single metric covers quality.
- Build your own evaluation data for your own task; public leaderboards are only a starting point.
- Evaluate the whole system (prompts, retrieval, tools), not only the model.

## Map of the methods in this chapter

| Method | Idea | Strength | Weakness |
|--------|------|----------|----------|
| [Language modeling metrics](ch03_2_understanding_language_modeling_metrics.md) | Measure how well the model predicts text (entropy, perplexity) | Cheap, objective, useful during training | Weak proxy for usefulness, especially after post-training |
| [Exact evaluation](ch03_3_exact_evaluation.md) | Unambiguous scores: tests pass, answers match references | Reliable and reproducible | Only fits tasks with checkable answers |
| [AI as a judge](ch03_4_ai_as_a_judge.md) | A model scores or compares outputs | Scalable, flexible, no reference needed | Biased, inconsistent, depends on the judge |
| [Comparative evaluation](ch03_5_ranking_models_with_comparative_evaluation.md) | People or models choose the better of two outputs, producing rankings | Matches how people judge quality | Costly, noisy, says little about absolute quality |

## Self-check questions

1. Give three reasons evaluating a foundation model is harder than evaluating a classifier.
2. What is benchmark contamination and why does it matter?
3. Why is a single run not enough to evaluate a generative system?
4. Why should you build your own evaluation set instead of relying on public benchmarks alone?

## Hands-on tie-in with this roadmap

- [Day 24: Dataset for evals](../../days/day22_day28/day24.md): hand-label a realistic evaluation set.
- [Day 154: Eval-first plan](../../days/day148_day154/day154.md): define the golden dataset and thresholds before building.

Next: [Understanding Language Modeling Metrics](ch03_2_understanding_language_modeling_metrics.md)

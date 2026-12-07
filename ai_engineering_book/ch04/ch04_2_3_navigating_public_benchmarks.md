# 4.2.3 Navigating Public Benchmarks

[Book index](../../ai_engineering_book.md) · [Model selection](ch04_2_model_selection.md) · Previous: [Model Build Versus Buy](ch04_2_2_model_build_versus_buy.md) · Next: [Design Your Evaluation Pipeline](ch04_3_design_your_evaluation_pipeline.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Use public benchmarks and leaderboards to shortlist models without being misled by them.

## What public benchmarks are

Standard test sets with fixed scoring, published so models can be compared. They typically target a capability:

| Capability | Examples of what is tested (check current benchmark lists) |
|------------|--------------------------------------------------------------|
| General and academic knowledge | Multi-subject multiple-choice exams |
| Reasoning | Logic puzzles, multi-step problems, commonsense questions |
| Math | Word problems and competition-style questions |
| Coding | Writing functions that pass tests; resolving issues in real repositories |
| Instruction following | Prompts with automatically checkable constraints |
| Truthfulness and hallucination | Questions designed to elicit common falsehoods |
| Safety | Harmful-request refusal tests, bias probes |
| Long context | Retrieving or reasoning over information in long inputs |
| Tool use and agents | Multi-step tasks in simulated environments |
| Multimodal | Questions about images, charts, or video |

Aggregators (leaderboards) collect many of these scores in one place, and may average them into an overall rank.

## Why they are useful

- A fast, free way to **shortlist** candidates.
- A shared language for discussing capability.
- Evidence for **trends** across model sizes and generations.

## Why they can mislead

1. **Relevance gap.** The benchmark may measure something unlike your task. A top math score says little about customer-support tone.
2. **Contamination.** If test questions appeared in training data, scores are inflated (see [Challenges of Evaluating Foundation Models](../ch03/ch03_1_challenges_of_evaluating_foundation_models.md)). Teams try to detect it with overlap checks and with perplexity (see [Perplexity Interpretation and Use Cases](../ch03/ch03_2_5_perplexity_interpretation_and_use_cases.md)), but it is hard to rule out.
3. **Saturation.** When top models are near the ceiling, differences are small or noise, and the benchmark stops being informative. New, harder benchmarks keep replacing older ones.
4. **Setup sensitivity.** Scores depend on prompt format, number of examples shown, sampling settings, answer extraction, and the evaluation harness. Two reports of the "same" benchmark may not be comparable.
5. **Self-reported results.** Numbers from the model's creator may use favorable settings. Prefer independent evaluations, and check that settings are stated.
6. **Aggregation hides detail.** An average rank blends unrelated skills and weights; the order can change with a different selection or weighting of benchmarks.
7. **Narrow formats.** Multiple-choice tests do not represent open-ended generation.
8. **Gaming.** Optimizing for known leaderboards can raise scores without improving real usefulness.
9. **Staleness.** Rankings reflect a snapshot; model versions change.

## How to read a leaderboard

Ask, for every benchmark you rely on:

- **What exactly does it test, and does that match my task?**
- **How is it scored?** (exact match, tests, judge, human votes)
- **Is it saturated, and what is the spread between top models relative to noise?**
- **Could it be contaminated?**
- **Were the settings published and consistent across models?**
- **Who ran the evaluation?**
- **How does the score for my slice (language, domain, length) look, not only the overall one?**

## Using benchmarks well

1. **Choose a few benchmarks that match your criteria** instead of looking at one aggregate rank.
2. **Use them to filter**, not to decide: keep a shortlist of models for your own evaluation.
3. **Re-run key benchmarks yourself** with fixed settings if a decision depends on them.
4. **Build a private benchmark** from your own tasks and keep it unpublished to limit leakage and overfitting.
5. **Keep a record** of the benchmark version, harness, and settings alongside any score you cite.
6. **Prefer relative comparisons** within one consistent setup over absolute numbers across sources.

## Takeaways

- Public benchmarks are a good shortlist tool and a poor final decision tool.
- Watch for relevance, contamination, saturation, setup differences, and aggregation effects.
- Your own evaluation set, built from your tasks, makes the final call.

## Self-check questions

1. Name four reasons a high benchmark score might not predict success in your application.
2. Why are self-reported scores less trustworthy than independent ones?
3. How can a private benchmark reduce leakage and overfitting?

## Hands-on tie-in with this roadmap

- [Day 83: Eval tooling](../../days/day78_day84/day83.md): automate evaluation runs and produce reports.
- [Day 154: Eval-first plan](../../days/day148_day154/day154.md): your own golden dataset as the decision basis.

Next: [Design Your Evaluation Pipeline](ch04_3_design_your_evaluation_pipeline.md)

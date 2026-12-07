# 3.5.1 Challenges of Comparative Evaluation

[Book index](../../ai_engineering_book.md) · [Comparative evaluation](ch03_5_ranking_models_with_comparative_evaluation.md) · Previous: [Ranking Models with Comparative Evaluation](ch03_5_ranking_models_with_comparative_evaluation.md) · Next: [The Future of Comparative Evaluation](ch03_5_2_the_future_of_comparative_evaluation.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand why a model's leaderboard position may not predict how it will perform in your application.

## 1. Preference is not correctness

Voters pick the answer they like, which may be the longer, friendlier, better formatted, or more confident one, not the more accurate one. Most voters cannot verify facts, code, or math in a quick comparison. Rankings can therefore reward style over substance.

## 2. The prompts are not your prompts

Public comparisons use whatever prompts visitors submit: casual questions, tests of the model, jokes. This distribution may be unlike your tasks (extracting fields, following internal policy, domain Q&A). A model that leads overall may be mediocre on your slice.

## 3. Weak standardization and quality control

- Prompts and conditions vary and are hard to reproduce.
- Voters differ in expertise, effort, and intent; some vote carelessly or adversarially.
- Verifying voter quality at scale is difficult.
- Results change over time as populations and models change.

## 4. Relative, not absolute, quality

A win only says one answer beat another. It does not say whether either was **good enough** to ship. Two poor answers still produce a winner. For product decisions you need absolute thresholds (for example accuracy, safety, latency), not only order.

## 5. Ratings hide detail

A single number averages over topics, difficulty, and languages. Slices matter: a model might lead in writing and trail in math. Without breakdowns you cannot tell which skills the score reflects.

## 6. Modeling assumptions

- **Transitivity:** rating systems assume that if A beats B and B beats C, A beats C. Real preferences can be circular across prompt types.
- **One-dimensional strength:** quality varies along many dimensions that one score collapses.
- **Uncertainty:** with few comparisons, rankings between close models are noise. Small gaps are often not meaningful.

## 7. Gaming and overfitting

If leaderboard rank drives marketing or investment, providers have an incentive to tune models for the voting setup, such as style that wins votes, or to optimize for known prompt patterns. Rank improvements may not carry over to real tasks.

## 8. Cost and coverage

Collecting enough comparisons is expensive. Pairs grow quadratically with the number of models, new models appear continuously, and each version needs fresh votes.

## 9. Judges are not neutral

When models act as the pairwise judge, the biases from [AI as a Judge](ch03_4_3_limitations_of_ai_as_a_judge.md) apply: position, verbosity, and self-preference.

## Practical implications

- Use public rankings only to **shortlist** candidates, not to decide.
- Test shortlisted models on **your own prompts** and thresholds.
- Look at breakdowns by category, language, and difficulty, and at uncertainty ranges.
- Pair comparative results with exact evaluation and calibrated judges.

## Takeaways

- Comparative rankings reflect preference on someone else's prompts, with limited quality control and uncertain generalization.
- They say who beat whom, not whether an answer is good enough.
- Shortlist with them; decide with your own evaluation.

## Self-check questions

1. Give two reasons a high-ranked model might underperform in your application.
2. Why is "model A beat model B" insufficient for a launch decision?
3. How can providers overfit to a voting-based leaderboard?

## Hands-on tie-in with this roadmap

- [Day 154: Eval-first plan](../../days/day148_day154/day154.md): your own golden dataset and thresholds as the real decision basis.

Next: [The Future of Comparative Evaluation](ch03_5_2_the_future_of_comparative_evaluation.md)

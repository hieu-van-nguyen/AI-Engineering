# 3.5 Ranking Models with Comparative Evaluation

[Book index](../../ai_engineering_book.md) · Previous: [What Models Can Act as Judges?](ch03_4_4_what_models_can_act_as_judges.md) · Next: [Challenges of Comparative Evaluation](ch03_5_1_challenges_of_comparative_evaluation.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Scoring one answer on an absolute scale is hard, and people disagree about what a "4 out of 5" means. It is usually **easier and more reliable to compare two answers and say which is better**. **Comparative evaluation** collects many such comparisons and turns them into a **ranking** of models.

This is how many public model leaderboards work: users see responses from two anonymous models to the same prompt and pick the better one.

## How it works

1. **Pick a prompt** (supplied by a user or drawn from a set).
2. **Generate responses** from two models (often hidden from the voter).
3. **A judge picks the better response**, or declares a tie. The judge may be a person or a model.
4. **Repeat for many prompts and model pairs.**
5. **Compute ratings** from the pairwise outcomes with a rating algorithm.

## From wins to ratings

Rating systems estimate a strength score for each model so that higher-rated models are expected to win more often.

- **Elo-style ratings** (from chess) update ratings after each comparison. The expected chance that A beats B is:

```
P(A beats B) = 1 / (1 + 10^((R_B − R_A) / 400))
```

Example: if both models have rating 1000, the chance is 0.5. If A is 1000 + 200 = 1200 and B is 1000, the chance A wins is about 0.76. With an update step of K = 32, an unexpected loss by A moves its rating down by about 24 points, while an expected win moves it up by about 8.

- **Bradley-Terry-style models** fit all comparisons at once to find strengths that best explain the observed wins. They are more stable than sequential updates when order of games is arbitrary.

Rating systems assume outcomes reflect an underlying one-dimensional strength. That is a simplification (see the challenges).

## How many comparisons are needed?

With `n` models there are `n(n−1)/2` possible pairs: 10 models give 45 pairs, 20 give 190. You do not need every pair, but you need enough comparisons for ratings to be stable and with reasonable uncertainty. Always report **confidence intervals** or at least the number of comparisons.

## Where comparative evaluation shines

- **Subjective and open-ended tasks:** chat quality, writing, creative output.
- **Choosing between two candidate versions** of your own app (prompt A versus prompt B, model X versus model Y).
- **Capturing human preference** directly, which is also what preference finetuning optimizes.

## What this section covers

- [Challenges of Comparative Evaluation](ch03_5_1_challenges_of_comparative_evaluation.md): why rankings can mislead.
- [The Future of Comparative Evaluation](ch03_5_2_the_future_of_comparative_evaluation.md): how to use it well and where it is heading.

## Self-check questions

1. Why is comparing two answers often easier than scoring one?
2. With ratings 1200 and 1000, who is expected to win and roughly how often?
3. Roughly how many pairs exist among 20 models?

## Hands-on tie-in with this roadmap

- [Day 147: Fine-tune evaluation](../../days/day141_day147/day147.md): compare tuned, base, and prompted models on a held-out set.

Next: [Challenges of Comparative Evaluation](ch03_5_1_challenges_of_comparative_evaluation.md)

# 3.5.2 The Future of Comparative Evaluation

[Book index](../../ai_engineering_book.md) · [Comparative evaluation](ch03_5_ranking_models_with_comparative_evaluation.md) · Previous: [Challenges of Comparative Evaluation](ch03_5_1_challenges_of_comparative_evaluation.md) · Next: [Summary](ch03_6_summary.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

See how comparative evaluation fits alongside other methods, how to use it for your own applications, and which improvements are likely. The "future" points below are reasoned directions, not predictions to rely on.

## Comparative evaluation complements, it does not replace

No single method covers everything:

| Need | Best-fit method |
|------|-----------------|
| Is the output verifiably correct? | Exact evaluation |
| Is it good along a defined quality dimension? | Calibrated AI judge with a rubric |
| Which of two versions do people prefer? | Comparative evaluation |
| How does the base model predict text? | Language modeling metrics |
| Is it good in real use? | Online metrics, user feedback, A/B tests |

Use the mix that matches the decision.

## Using comparison inside your own project

- **Private pairwise tests.** Compare two prompts, models, or retrieval settings on your own evaluation set. Have domain experts or a calibrated judge pick the better output, with order randomized.
- **A/B tests with real users.** Serve version A to some users and version B to others, and compare outcomes (task success, ratings, retention). This measures what matters most.
- **Side-by-side review sessions.** Teams read pairs of outputs and note why one is better; the notes become rubrics and test cases.
- **Win rate against a baseline.** Report "new version wins X of N comparisons against the current one, with ties", along with the sample size.
- **Custom leaderboards.** Keep an internal ranking of candidate models on your tasks and re-run it when new models appear.

## Improvements the field is likely to pursue

- **Better controls for style effects**, such as adjusting for length and formatting so that substance counts more.
- **Slicing by task category, difficulty, and language**, giving rankings per use case instead of one global number.
- **Task-specific and private evaluations** that resist overfitting because prompts are not public.
- **Mixing human and AI judges**, with humans calibrating and auditing model judges at scale.
- **Evaluation of longer, multi-step work**, such as agents, where a single answer comparison is insufficient and comparisons must cover whole trajectories and outcomes.
- **More rigorous reporting:** confidence intervals, number of comparisons, voter and prompt descriptions.
- **Continuous, online evaluation** using real traffic and feedback signals.

## Reporting results responsibly

Whenever you share a comparative result, include: the prompts used (or their description), who or what judged, the number of comparisons, ties, uncertainty, and the date and versions of the models. This lets readers judge how far to trust it.

## Takeaways

- Comparative evaluation is one tool among several; combine it with exact checks and calibrated judges.
- For your application, run your own pairwise tests and A/B experiments.
- Expect better controls, slicing, and reporting standards, but keep validating against your own goals.

## Self-check questions

1. Which method would you use to decide between two prompt versions with real users?
2. What details should accompany a win-rate result?
3. Why are private, task-specific comparisons harder to game than public ones?

## Hands-on tie-in with this roadmap

- [Day 130: Online evaluation](../../days/day127_day133/day130.md): sampled traffic, judge scoring, and user feedback signals.
- [Day 147: Fine-tune evaluation](../../days/day141_day147/day147.md): tuned versus base versus prompted comparison on held-out data.

Next: [Summary](ch03_6_summary.md)

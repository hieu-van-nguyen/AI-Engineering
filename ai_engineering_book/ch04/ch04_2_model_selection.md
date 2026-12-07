# 4.2 Model Selection

[Book index](../../ai_engineering_book.md) · Previous: [Cost and Latency](ch04_1_4_cost_and_latency.md) · Next: [Model Selection Workflow](ch04_2_1_model_selection_workflow.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

There are many models to choose from: commercial APIs, open-weight models, large and small, general and specialized. There is no single best model, only the best fit for your criteria, constraints, and budget. Model selection is an ongoing engineering decision, not a one-time pick, because new models and pricing keep appearing.

The decision has two intertwined parts:

1. **Which model** meets your criteria (quality, cost, latency, features).
2. **How you get it**: use someone else's hosted API, host an open model yourself, or (rarely) train your own.

## What this section covers

| Topic | Question |
|-------|----------|
| [Model Selection Workflow](ch04_2_1_model_selection_workflow.md) | In what order do you narrow the options and test them? |
| [Model Build Versus Buy](ch04_2_2_model_build_versus_buy.md) | Use a hosted model, self-host an open one, or build? |
| [Navigating Public Benchmarks](ch04_2_3_navigating_public_benchmarks.md) | How do you use public leaderboards without being misled? |

## Principles

- **Start from your evaluation criteria**, not from the model's reputation.
- **Separate hard constraints from soft goals**: some attributes cannot be changed (license, data location), others can be improved (quality via prompting or finetuning).
- **Test on your own data.** Public numbers are only a starting point.
- **Plan to switch.** Keep a thin abstraction so replacing the model is cheap.

## Self-check questions

1. What two decisions make up model selection?
2. Why should you plan for switching models later?

## Hands-on tie-in with this roadmap

- [Day 9: First API call](../../days/day8_day14/day9.md): compare two providers on the same prompt.
- [Day 57: Local inference](../../days/day57_day63/day57.md): run a small open model locally and compare it with an API.

Next: [Model Selection Workflow](ch04_2_1_model_selection_workflow.md)

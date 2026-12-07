# 2.4 Sampling

[Book index](../../ai_engineering_book.md) · Previous: [Preference Finetuning](ch02_3_2_preference_finetuning.md) · Next: [Sampling Fundamentals](ch02_4_1_sampling_fundamentals.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

A trained model does not output text directly. It outputs a **probability for every possible next token**. **Sampling** is how a token is chosen from those probabilities, and it is repeated token by token to produce a response. The same model can behave very differently depending on how you sample.

Sampling is a lever you control without retraining anything.

## What this section covers

| Topic | Question it answers |
|-------|---------------------|
| [Sampling Fundamentals](ch02_4_1_sampling_fundamentals.md) | How do probabilities become a token? |
| [Sampling Strategies](ch02_4_2_sampling_strategies.md) | What do temperature, top-k, top-p, and stopping conditions do? |
| [Test Time Compute](ch02_4_3_test_time_compute.md) | Can spending more compute per query improve answers? |
| [Structured Outputs](ch02_4_4_structured_outputs.md) | How do you get reliable JSON or schema-shaped output? |
| [The Probabilistic Nature of AI](ch02_4_5_the_probabilistic_nature_of_ai.md) | Why is output inconsistent and sometimes wrong, and how do you design for it? |

## Why it matters for builders

- Decoding settings change creativity, consistency, and failure rate.
- Quality can sometimes be raised by sampling more outputs and choosing among them, trading cost for accuracy.
- Output format reliability depends on both prompting and constrained decoding.
- Variation between runs is built into the system and must be handled in testing and design.

## Self-check questions

1. What does a model output at each step before a token is chosen?
2. Name two ways sampling affects an application without changing the model's weights.

## Hands-on tie-in with this roadmap

- [Day 8: How LLMs work (intro)](../../days/day8_day14/day8.md): temperature, top-p, and what the model predicts.

Next: [Sampling Fundamentals](ch02_4_1_sampling_fundamentals.md)

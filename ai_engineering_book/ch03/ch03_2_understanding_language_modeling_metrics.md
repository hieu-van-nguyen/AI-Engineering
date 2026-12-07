# 3.2 Understanding Language Modeling Metrics

[Book index](../../ai_engineering_book.md) · Previous: [Challenges of Evaluating Foundation Models](ch03_1_challenges_of_evaluating_foundation_models.md) · Next: [Entropy](ch03_2_1_entropy.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

A language model is trained to predict the next token. So the most direct way to measure it is to ask: **how well does it predict real text it has not seen?** The metrics in this section all come from information theory and are linked in a chain:

```
Entropy  ->  Cross entropy  ->  Bits-per-character / bits-per-byte  ->  Perplexity
(how unpredictable is the data?)  (how well does the model match it?)  (normalize for tokenizers)  (a friendlier scale)
```

## What each piece answers

| Concept | Question | Note |
|---------|----------|------|
| [Entropy](ch03_2_1_entropy.md) | How much uncertainty is in the text itself? | Property of the data, not the model |
| [Cross entropy](ch03_2_2_cross_entropy.md) | How surprised is the model by the real text? | The standard training loss |
| [Bits-per-character and bits-per-byte](ch03_2_3_bits_per_character_and_bits_per_byte.md) | Can I compare models with different tokenizers? | Normalizes per character or byte |
| [Perplexity](ch03_2_4_perplexity.md) | What is the effective number of choices per token? | Exponentiated cross entropy |
| [Interpretation and use cases](ch03_2_5_perplexity_interpretation_and_use_cases.md) | When is it useful, and when misleading? | Helpful for training, contamination checks, data filtering |

## Why these metrics exist

- They are **cheap and objective**: only text and the model's token probabilities are needed, no human labels.
- They track **training progress** and let you compare base models.
- They are **proxies**: lower perplexity means better prediction, not necessarily a more useful assistant. Later sections cover metrics that target usefulness directly.

## A note on log bases

Information theory is usually written with base-2 logarithms (units: **bits**). Machine-learning code usually uses natural logarithms (units: **nats**). The two differ by a constant factor:

```
bits = nats / ln(2)  ≈  nats × 1.4427
```

Each note states which base it uses, since the formulas for perplexity change with the base.

## Hands-on tie-in with this roadmap

- [Day 33: Probability & stats](../../days/day29_day35/day33.md): entropy, cross-entropy, and KL divergence with a simulation.

Next: [Entropy](ch03_2_1_entropy.md)

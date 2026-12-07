# 3.2.1 Entropy

[Book index](../../ai_engineering_book.md) · [Language modeling metrics](ch03_2_understanding_language_modeling_metrics.md) · Previous: [Understanding Language Modeling Metrics](ch03_2_understanding_language_modeling_metrics.md) · Next: [Cross Entropy](ch03_2_2_cross_entropy.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand entropy as a measure of how unpredictable a source of text is.

## Definition

For a distribution over outcomes with probabilities `p(x)`, the **entropy** is the average surprise:

```
H(p) = − Σ p(x) · log₂ p(x)        (units: bits)
```

With natural logarithms the unit is **nats**. Rarer outcomes carry more surprise (more bits); likely outcomes carry little.

## Worked examples (log base 2)

| Distribution | Entropy | Reading |
|--------------|---------|---------|
| Fair coin, (0.5, 0.5) | 1 bit | One yes/no question's worth of uncertainty |
| Biased coin, (0.9, 0.1) | about 0.47 bits | Mostly predictable |
| Three outcomes, (0.5, 0.25, 0.25) | 1.5 bits | Between one and two yes/no questions |
| Four equally likely outcomes | 2 bits | Two yes/no questions |

Entropy is **highest when all outcomes are equally likely** and **zero when one outcome is certain**.

## Entropy and language

Think of each next token as an outcome drawn from some true distribution.

- Text that is highly predictable (formulaic code, boilerplate, repeated phrases) has **low entropy per token**.
- Free-flowing creative writing has **higher entropy per token**.
- Different languages, domains, and tokenizations have different entropies.

The "true" entropy of a language is not directly known. We estimate it from data, and a model's average surprise on that data gives an **upper bound**: a model can do no better than the real entropy, only match or exceed it.

## Information-theoretic intuition

Entropy is also the minimum average number of bits needed to encode outcomes from the distribution. A model that predicts text well is effectively a good **compressor**: it assigns short codes to likely tokens. This connection is why language modeling and compression are closely related.

## Takeaways

- Entropy measures average uncertainty (surprise) in the data.
- It is a property of the data, not of the model.
- It sets the floor that no model's cross entropy can go below.

## Self-check questions

1. Compute the entropy of a distribution (0.5, 0.25, 0.25) in bits.
2. When is entropy highest for a fixed number of outcomes?
3. Why does predictable text have lower entropy?

## Hands-on tie-in with this roadmap

- [Day 33: Probability & stats](../../days/day29_day35/day33.md): compute entropy in a notebook.

Next: [Cross Entropy](ch03_2_2_cross_entropy.md)

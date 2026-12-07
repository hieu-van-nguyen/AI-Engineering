# 3.2.4 Perplexity

[Book index](../../ai_engineering_book.md) · [Language modeling metrics](ch03_2_understanding_language_modeling_metrics.md) · Previous: [Bits-per-Character and Bits-per-Byte](ch03_2_3_bits_per_character_and_bits_per_byte.md) · Next: [Perplexity Interpretation and Use Cases](ch03_2_5_perplexity_interpretation_and_use_cases.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand perplexity, how to compute it, and what it measures.

## Definition

**Perplexity** is the exponentiated cross entropy:

```
perplexity = 2^(cross entropy in bits)  =  e^(cross entropy in nats)
```

The base of the exponent must **match the base of the logarithm** used for cross entropy. The result is the same either way.

## Intuition: effective number of choices

Perplexity can be read as how many equally likely options the model is, on average, "choosing between" at each step.

- A model that always puts all probability on the right token has perplexity **1**.
- A model that spreads probability evenly over 4 tokens at every step has cross entropy 2 bits and perplexity 2² = **4**.
- Higher perplexity means more uncertainty and worse prediction.

## Worked examples

| Case | Cross entropy | Perplexity |
|------|---------------|------------|
| Uniform over 4 outcomes | 2 bits | 4 |
| True distribution (0.5, 0.25, 0.25) with perfect model | 1.5 bits | about 2.83 |
| Same data, wrong model (0.25, 0.5, 0.25) | 1.75 bits | about 3.36 |
| Training loss of 2.0 nats | 2.0 nats (about 2.89 bits) | e² ≈ 7.39 |

The wrong model has higher perplexity than the correct one on the same data, as expected.

## Computing it from token probabilities

Many APIs and libraries expose the log-probability of each token. With natural-log probabilities of the **actual** tokens in a text:

```python
import math

def perplexity(token_logprobs):
    """token_logprobs: natural-log probabilities the model assigned to each actual token."""
    avg_nll = -sum(token_logprobs) / len(token_logprobs)
    return math.exp(avg_nll)
```

Checks: if every token had probability 0.25, each log-probability is ln(0.25) and the result is 4.

## Conditions for a meaningful number

- **Held-out text.** Evaluate on data the model did not train on.
- **Same tokenizer.** Per-token perplexity is only comparable between models using the same tokenization; otherwise use bits-per-byte.
- **Same context and formatting.** Results depend on context length, prompt, and special tokens.
- **Same data.** Different corpora have different baselines.

## Takeaways

- Perplexity is `exp(cross entropy)`, an effective number of choices per token.
- Lower is better; 1 is perfect.
- Match the logarithm base to the exponent, and compare only under the same conditions.

## Self-check questions

1. What perplexity does a model that is uniform over 8 tokens have?
2. If cross entropy is 3 bits, what is perplexity?
3. Why must the exponent base match the logarithm base?

## Hands-on tie-in with this roadmap

- [Day 33: Probability & stats](../../days/day29_day35/day33.md): relate loss values to perplexity in a notebook.

Next: [Perplexity Interpretation and Use Cases](ch03_2_5_perplexity_interpretation_and_use_cases.md)

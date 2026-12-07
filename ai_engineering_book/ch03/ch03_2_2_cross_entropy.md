# 3.2.2 Cross Entropy

[Book index](../../ai_engineering_book.md) · [Language modeling metrics](ch03_2_understanding_language_modeling_metrics.md) · Previous: [Entropy](ch03_2_1_entropy.md) · Next: [Bits-per-Character and Bits-per-Byte](ch03_2_3_bits_per_character_and_bits_per_byte.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand cross entropy as the measure of how well a model's predicted distribution matches the real data.

## Definition

Let `p` be the true distribution of the data and `q` the model's predicted distribution. The **cross entropy** is:

```
H(p, q) = − Σ p(x) · log₂ q(x)        (bits)
```

It is the average surprise when the data follows `p` but you use the model `q` to assign probabilities. If the model matches the truth exactly (`q = p`), cross entropy equals the entropy `H(p)`. Any mismatch makes it larger.

## Relationship to KL divergence

```
H(p, q) = H(p) + KL(p ‖ q)
```

`KL(p ‖ q)` is the extra cost caused by the model being wrong. It is zero only when `q = p`. Since `H(p)` is fixed by the data, **lowering cross entropy means lowering KL**, which means getting the model closer to the truth.

## Worked example (log base 2)

True distribution `p = (0.5, 0.25, 0.25)`; model `q = (0.25, 0.5, 0.25)`:

```
H(p)    = 1.5 bits
H(p, q) = 0.5·2 + 0.25·1 + 0.25·2 = 1.75 bits
KL      = 1.75 − 1.5 = 0.25 bits
```

The model wastes a quarter of a bit per token because it put its probability in the wrong places.

## Cross entropy in language models

- In practice we do not know `p`. We use real text as samples: for each position, the "true" distribution puts all probability on the actual next token.
- Then cross entropy reduces to the **average negative log-probability the model assigned to the true next tokens**:

```
cross entropy ≈ −(1/N) · Σ log q(actual token_i | previous tokens)
```

- This is exactly the **training loss** for next-token prediction (usually reported in nats). Evaluating it on **held-out** text measures generalization.

## Caveats

- The value depends on the **tokenizer**: a model with a larger vocabulary or different splitting produces a different number per token. See the next note for how to normalize.
- It depends on the **text distribution**: code, chat, and legal text have different baselines.
- It is a **per-token average**, so compare like with like (same data, same tokenization).

## Takeaways

- Cross entropy measures how many bits the model needs on average to encode the real data.
- It equals entropy plus the model's KL divergence from the truth.
- It is the standard next-token training loss and is also used for evaluation on held-out data.

## Self-check questions

1. Write the relationship between entropy, cross entropy, and KL divergence.
2. In the worked example, what do 1.75 and 0.25 each represent?
3. Why can't you compare per-token cross entropy across models with different tokenizers?

## Hands-on tie-in with this roadmap

- [Day 33: Probability & stats](../../days/day29_day35/day33.md): entropy, cross-entropy, and KL divergence.

Next: [Bits-per-Character and Bits-per-Byte](ch03_2_3_bits_per_character_and_bits_per_byte.md)

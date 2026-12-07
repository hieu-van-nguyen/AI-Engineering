# 3.2.3 Bits-per-Character and Bits-per-Byte

[Book index](../../ai_engineering_book.md) · [Language modeling metrics](ch03_2_understanding_language_modeling_metrics.md) · Previous: [Cross Entropy](ch03_2_2_cross_entropy.md) · Next: [Perplexity](ch03_2_4_perplexity.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Learn how to compare language models fairly when they use different tokenizers or alphabets.

## The problem

Cross entropy is measured **per token**. But one model's token may be a short piece and another's a whole word. A model that splits text into many small tokens pays less "per token" simply because each token carries less information. Comparing per-token numbers across tokenizers is therefore misleading.

## The fix: normalize to a common unit

Instead of dividing total bits by the number of tokens, divide by the number of **characters** or **bytes** in the text.

```
bits-per-character (BPC) = total bits to encode the text / number of characters
bits-per-byte (BPB)      = total bits to encode the text / number of bytes
```

If you already have cross entropy in bits per token, convert with the average text length per token:

```
BPC = (bits per token) / (average characters per token)
BPB = (bits per token) / (average bytes per token)
```

## Worked examples

- A model has cross entropy of 3 bits per token, and its tokenizer averages 4 characters per token: BPC = 3 / 4 = **0.75**.
- Another model, using a different tokenizer, averages 5 characters per token and also has 3 bits per token: BPC = 3 / 5 = **0.6**. The per-token numbers are identical, yet the second model is better, because each of its tokens covers more text. Only the normalized values reveal this.

If your loss is in nats, convert first: bits = nats / ln(2), roughly nats × 1.4427.

## Characters vs bytes

| Unit | Pros | Cons |
|------|------|------|
| Character | Intuitive for text | A "character" can be one or several bytes depending on encoding; scripts differ in how many characters carry meaning |
| Byte | Same definition for any text encoded as bytes (for example UTF-8) | Less intuitive; multi-byte scripts have more bytes per visible character |

Bytes give a **universal denominator**, which is why bits-per-byte is a common way to compare models with different vocabularies. Note that BPB still depends on the dataset and encoding, so compare on the same text.

## What it is used for

- Comparing base models with different tokenizers on the same held-out corpus.
- Comparing across languages or scripts more fairly than per-token numbers allow.
- Tracking compression quality: lower BPB means the model compresses the text better.

## Takeaways

- Per-token metrics are not comparable across tokenizers.
- BPC and BPB divide by characters or bytes so models can be compared on the same footing.
- Always compute on the same text with the same encoding.

## Self-check questions

1. Why does a smaller average token size make per-token cross entropy look better?
2. Convert 3 bits per token with 4 characters per token into BPC.
3. Why is bits-per-byte more universal than bits-per-character?

## Hands-on tie-in with this roadmap

- [Day 10: Tokenization](../../days/day8_day14/day10.md): see how tokenizers split text differently.
- [Day 33: Probability & stats](../../days/day29_day35/day33.md): practice with bits and nats.

Next: [Perplexity](ch03_2_4_perplexity.md)

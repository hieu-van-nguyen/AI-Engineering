# 2.2.1 Model Architecture

[Book index](../../ai_engineering_book.md) · [Modeling](ch02_2_modeling.md) · Previous: [Modeling](ch02_2_modeling.md) · Next: [Model Size](ch02_2_2_model_size.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Know the Transformer well enough to explain why modern language models behave and scale the way they do, and what alternatives exist.

## Before the Transformer

Earlier sequence models (recurrent networks) processed text one token at a time, passing a hidden state forward. Two problems followed:

- **Sequential computation** made training slow and hard to parallelize.
- **A single compressed state** struggled to carry information across long inputs.

Attention mechanisms were first added to these models to let the decoder look back at the input. The 2017 Transformer made attention the main building block and dropped the recurrence.

## The Transformer in brief

A Transformer is a stack of identical blocks. Each block mixes information across positions with **attention** and then transforms each position with a small feed-forward network. Residual connections and normalization keep deep stacks trainable.

Key parts:

- **Token embeddings:** turn token IDs into vectors.
- **Positional information:** tells the model about token order, since attention alone ignores order.
- **Self-attention:** each position decides which other positions matter.
- **Feed-forward (MLP) layers:** per-position processing that holds much of the model's capacity.
- **Output layer:** produces a score for every token in the vocabulary.

### How attention works (intuition)

Each token creates three vectors:

- a **query** (what I am looking for),
- a **key** (what I contain),
- a **value** (what I will pass along).

The query is compared with all keys; the resulting weights decide how much of each value to mix in. In a **decoder** (generation) model, a causal mask stops tokens from looking at future tokens. **Multi-head** attention runs several of these in parallel so the model can track different relationships at once.

## Two phases of generation

- **Prefill:** process the whole prompt in parallel. Compute-bound and quick per token.
- **Decode:** generate output tokens one at a time, each depending on the previous ones. Memory-bound and slower per token. A cache of earlier keys and values (the **KV cache**) avoids recomputing them.

This is why long outputs add latency and why long prompts add memory pressure.

## Why context length is expensive

Attention compares every token with every other token, so its cost rises quickly as the context grows, and the KV cache grows with it. Longer context windows need engineering to remain affordable, and models often use long inputs less reliably than short ones.

## Families of Transformer models

| Family | Direction | Typical use |
|--------|-----------|-------------|
| Encoder-only | Reads the whole input both ways | Classification, embeddings, extraction |
| Decoder-only | Predicts the next token left to right | Chat, generation, most modern assistants |
| Encoder-decoder | Encodes input, then decodes output | Translation, summarization |

Most current general-purpose assistants are decoder-only.

## Mixture of experts (MoE)

A **mixture-of-experts** model has many parallel feed-forward "experts" and a router that sends each token to a few of them. The model has a large total parameter count but uses only a fraction per token. This can improve quality for a given compute cost at inference, while still needing memory for all experts.

## Alternatives and extensions

- **State-space and recurrent-style models** aim for cheaper handling of long sequences by compressing history into a state. They are an active research area and often combined with attention.
- **Hybrid designs** mix attention layers with other layer types.
- **Efficiency tweaks** such as grouped or sparse attention reduce the cost of long contexts.

The Transformer remains the dominant design, but expect change; judge architectures by measured quality, speed, and cost on your tasks.

## Takeaways

- The Transformer's attention lets every token consult every other token and trains in parallel.
- Generation has a parallel prefill phase and a sequential decode phase; the KV cache speeds decode.
- Context length costs compute and memory; MoE trades memory for cheaper compute per token.

## Self-check questions

1. Explain queries, keys, and values in one sentence each.
2. Why is decoding slower per token than prefill?
3. What does a causal mask do?
4. What does MoE change about total versus active parameters?

## Hands-on tie-in with this roadmap

- [Day 47: Attention](../../days/day43_day49/day47.md): implement single-head attention.
- [Day 48: Transformer block](../../days/day43_day49/day48.md): build one block with tests.
- [Day 51: Review](../../days/day50_day56/day51.md): explain the Transformer paper in your own words.

Next: [Model Size](ch02_2_2_model_size.md)

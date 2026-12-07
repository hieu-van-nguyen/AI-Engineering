# 2.2.2 Model Size

[Book index](../../ai_engineering_book.md) · [Modeling](ch02_2_modeling.md) · Previous: [Model Architecture](ch02_2_1_model_architecture.md) · Next: [Post-Training](ch02_3_post_training.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand what "model size" means, how size, data, and compute relate, and what limits scaling.

## What size means

- **Parameters:** the learned numbers in the network. More parameters usually means more capacity to store patterns and handle complex tasks. Names often include the count (for example "7B" means about seven billion).
- **Training tokens:** how much text the model was trained on.
- **Training compute:** the total arithmetic performed, driven by both parameters and tokens.
- **Active vs total parameters:** in mixture-of-experts models only some parameters run per token, so "size" can mean either.

A bigger model needs more memory to run and more compute per token, so it is typically slower and costlier to serve.

## A quick memory estimate

To hold a model for inference you need memory for its weights:

```
weight memory ≈ number of parameters × bytes per parameter
```

For illustration, a model with 7 billion parameters stored at 2 bytes each needs about 14 GB just for the weights. More memory is needed for the KV cache and activations. Lower-precision formats (quantization) shrink this. Treat the numbers as estimates and check the actual requirements of the model you use.

## Scaling laws

Studies of how performance changes with size found smooth, predictable relationships:

- Early work (around 2020) showed loss falling steadily as parameters, data, and compute increase.
- Later work (around 2022) argued that many models were **undertrained**: for a fixed compute budget, parameters and training tokens should grow together instead of making the model very large on a modest amount of data. This is often called a compute-optimal approach.

Practical lessons:

- Bigger is not automatically better if data and training are insufficient.
- A smaller model trained on more data can match a larger one and is cheaper to serve.
- For a model that will be used heavily, spending extra on training to get a smaller, better model can pay off at inference.

## What limits scaling

| Limit | Why it matters |
|-------|----------------|
| **Data** | High-quality public text is finite; filtering reduces it further; machine-written text is mixing in |
| **Compute and cost** | Frontier training runs are extremely expensive and need specialized hardware |
| **Energy and hardware supply** | Power and chip availability constrain data centers |
| **Inference cost** | Larger models cost more per request and add latency |
| **Diminishing returns** | Each doubling buys less improvement on some tasks |

## Ways to get more from less

- **Better data and training recipes** (quality over raw volume).
- **Distillation:** train a smaller model to imitate a larger one.
- **Quantization:** store weights at lower precision.
- **Mixture of experts:** large capacity with less compute per token.
- **Post-training and test-time techniques:** improve behavior without enlarging the base model (see the next sections).

## Choosing a size as a builder

- Start with a capable model to find what is possible, then test smaller or cheaper models on your evaluation set.
- Match size to the task: classification and extraction often work well on small models; open-ended reasoning may need larger ones.
- Count total cost: price per request, latency, hosting needs, and engineering effort.

## Takeaways

- Size means parameters, but data and compute matter just as much.
- Scaling laws guide how to balance parameters and data; both matter.
- Cost and latency push builders toward the smallest model that meets the quality target.

## Self-check questions

1. Estimate the weight memory for a model with 13 billion parameters at 2 bytes each.
2. What does it mean for a model to be undertrained?
3. Name two ways to get a smaller model close to a larger one's quality.

## Hands-on tie-in with this roadmap

- [Day 53: Model families](../../days/day50_day56/day53.md): scaling laws and context length.
- [Day 142: Inference servers](../../days/day141_day147/day142.md): GPU memory math, batching, and quantization.
- [Day 148: Distillation & small models](../../days/day148_day154/day148.md): a strong model labels data for a smaller one.

Next: [Post-Training](ch02_3_post_training.md)

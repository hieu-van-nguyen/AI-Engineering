# 7.3.1 Backpropagation and Trainable Parameters

[Book index](../../ai_engineering_book.md) · [Memory bottlenecks](ch07_3_memory_bottlenecks.md) · Previous: [Memory Bottlenecks](ch07_3_memory_bottlenecks.md) · Next: [Memory Math](ch07_3_2_memory_math.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand how a model learns during training, and why the number of **trainable parameters** drives memory use.

## How training works in four steps

1. **Forward pass:** feed inputs through the model to produce predictions. Intermediate results (**activations**) are computed along the way.
2. **Loss:** compare predictions with the targets to get a single number measuring error (for language models, cross entropy; see [Cross Entropy](../ch03/ch03_2_2_cross_entropy.md)).
3. **Backward pass (backpropagation):** apply the chain rule from the loss back through the layers to compute a **gradient** for each trainable parameter: how much the loss would change if that parameter changed slightly.
4. **Update:** the **optimizer** uses the gradients to adjust the parameters, then the cycle repeats on the next batch.

```
inputs -> forward -> predictions -> loss -> backward (gradients) -> optimizer update -> new weights
```

## Why the backward pass needs memory

- **Gradients:** one gradient value for every trainable parameter, so gradient memory scales with the number of trainable parameters.
- **Activations:** the backward pass needs the forward pass's intermediate results. They are stored until used, and grow with **batch size**, **sequence length**, and **model depth**.
- **Optimizer states:** many optimizers keep extra values per parameter. A widely used optimizer (Adam and its variants) tracks two running statistics for each trainable parameter, so it adds **two values per trainable parameter**. Simpler optimizers keep fewer.

## Trainable versus frozen parameters

A parameter is **trainable** if its gradient is computed and it is updated. It is **frozen** if it is held fixed.

| | Trainable | Frozen |
|--|-----------|--------|
| Needs the weight in memory | Yes | Yes |
| Needs a gradient | Yes | No |
| Needs optimizer state | Yes | No |
| Changes during training | Yes | No |

Frozen weights still occupy memory (they are used in the forward pass), but they add **no gradient or optimizer memory**. This is why freezing most of a model saves so much.

Activations still flow *through* frozen layers, so activation memory does not disappear just because layers are frozen, although layers before the earliest trainable one do not need their activations stored for the backward pass.

## Ways to choose trainable parameters

| Approach | Trainable set | Notes |
|----------|---------------|-------|
| **Full finetuning** | All parameters | Maximum flexibility; maximum memory |
| **Partial finetuning** | Some layers (for example, the last few) | Cheaper; usually less effective |
| **Add-on modules (adapters)** | Small new modules inserted into the model | Few parameters; original weights frozen |
| **Low-rank updates (LoRA)** | Small matrices that represent the weight change | Popular; see [Parameter-Efficient Finetuning](ch07_4_1_parameter_efficient_finetuning.md) |
| **Prompt or prefix tuning** | Learned vectors added to the input | Very few parameters; less flexible |

## Why this matters for planning

- The **trainable fraction** decides gradient and optimizer memory.
- **Sequence length and batch size** decide activation memory.
- **Total weights** (trainable or not) decide the baseline memory.

[Memory Math](ch07_3_2_memory_math.md) turns these into numbers.

## Takeaways

- Training = forward pass, loss, backward pass (gradients), optimizer update.
- Memory grows with trainable parameters (gradients, optimizer states) and with batch size and sequence length (activations).
- Freezing weights removes gradient and optimizer memory but not the weights or most activations.

## Self-check questions

1. What does backpropagation compute, and why does it need stored activations?
2. How many extra values per trainable parameter does an Adam-style optimizer keep?
3. What does freezing a parameter save, and what does it not save?

## Hands-on tie-in with this roadmap

- [Day 54: Pretraining & alignment](../../days/day50_day56/day54.md): the training loop conceptually.
- [Day 56: PEFT/LoRA](../../days/day50_day56/day56.md): choose trainable parameters with the `peft` library.

Next: [Memory Math](ch07_3_2_memory_math.md)

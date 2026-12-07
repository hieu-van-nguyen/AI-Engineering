# 7.3.3 Numerical Representations

[Book index](../../ai_engineering_book.md) · [Memory bottlenecks](ch07_3_memory_bottlenecks.md) · Previous: [Memory Math](ch07_3_2_memory_math.md) · Next: [Quantization](ch07_3_4_quantization.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand the number formats used in training and inference, and how they trade memory and speed against range and precision.

## Floating-point basics

A floating-point number is stored as three parts:

```
sign (1 bit)  |  exponent (range)  |  mantissa / fraction (precision)
```

- The **exponent** sets the **range**: how large or small a value can be.
- The **mantissa** sets the **precision**: how finely values are distinguished.
- More bits means a wider range, more precision, more memory, and usually slower arithmetic.

## Common formats

| Format | Bits | Bytes | Exponent bits | Mantissa bits | Notes |
|--------|------|-------|---------------|---------------|-------|
| FP32 (single) | 32 | 4 | 8 | 23 | Standard full precision; very stable |
| FP16 (half) | 16 | 2 | 5 | 10 | More precision than BF16, but a narrow range (the largest value is about 65,504), so overflow or underflow can occur |
| BF16 (brain float) | 16 | 2 | 8 | 7 | Same range as FP32, less precision; very popular for training because it avoids many overflow issues |
| FP8 (variants) | 8 | 1 | varies | varies | Supported on newer hardware; used carefully for speed and memory |
| INT8 | 8 | 1 | none | none | Integers, mainly for inference after quantization |
| INT4 | 4 | 0.5 | none | none | Integers, aggressive compression for inference or frozen weights |

Hardware support differs by accelerator generation; check what your hardware accelerates well.

## Why range matters

Training values (gradients, activations) can be very small or very large. A format with a narrow range may **overflow** (become infinity) or **underflow** (become zero), causing training to fail or silently degrade. BF16's FP32-like range is why it became a default for large-model training. FP16 training usually needs **loss scaling** (temporarily multiplying the loss so small gradients do not underflow) to stay stable.

## Why precision matters

Small updates can be lost when added to large numbers in low precision (an update smaller than the precision gap is rounded away). This is why training often keeps a **32-bit master copy of the weights** and 32-bit optimizer states while computing in 16-bit (see [Memory Math](ch07_3_2_memory_math.md)).

## Mixed-precision training

A standard approach:

1. Keep **master weights and optimizer states** in 32-bit.
2. Do the **forward and backward passes** in 16-bit (BF16 or FP16) for speed and memory.
3. Apply updates to the 32-bit master copy, then refresh the 16-bit working copy.

It gets most of the speed and memory benefit while preserving the stability of full precision where it matters.

## Format choices in practice

| Situation | Typical choice |
|-----------|----------------|
| Training or finetuning on modern accelerators | BF16 compute with FP32 master states |
| Training on hardware without good BF16 | FP16 with loss scaling |
| Serving a model at full quality | 16-bit |
| Serving with tight memory or cost | INT8 or INT4 quantized weights (see [Quantization](ch07_3_4_quantization.md)) |
| Very large-scale training on newest hardware | FP8 with careful recipes |

## Practical warnings

- **Do not mix formats casually.** A model trained in one format and served in another can behave slightly differently; evaluate after any change.
- **Numerical issues look like quality problems:** loss spikes, NaN values, or sudden degradation may come from range or precision.
- **Lower precision is not free:** check accuracy on your evaluation set when you lower it.

## Takeaways

- Number formats trade bits for range and precision: FP32, FP16, BF16, FP8, INT8, INT4.
- BF16 has FP32's range; FP16 has more precision but a narrow range.
- Mixed precision computes in 16-bit and keeps 32-bit master copies for stability.

## Self-check questions

1. Which has the wider range, FP16 or BF16?
2. Why do training recipes often keep a 32-bit master copy of the weights?
3. What is loss scaling for?

## Hands-on tie-in with this roadmap

- [Day 57: Local inference](../../days/day57_day63/day57.md): run a small open model locally and see quantization basics.
- [Day 142: Inference servers](../../days/day141_day147/day142.md): quantization and its effect on memory.

Next: [Quantization](ch07_3_4_quantization.md)

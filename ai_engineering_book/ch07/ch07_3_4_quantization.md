# 7.3.4 Quantization

[Book index](../../ai_engineering_book.md) · [Memory bottlenecks](ch07_3_memory_bottlenecks.md) · Previous: [Numerical Representations](ch07_3_3_numerical_representations.md) · Next: [Finetuning Techniques](ch07_4_finetuning_techniques.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand how quantization shrinks a model, what it costs in quality, and how it combines with finetuning.

## What quantization is

**Quantization** stores numbers (usually the weights, sometimes activations too) in **fewer bits**. A weight that was a 16-bit float becomes, say, an 8-bit or 4-bit integer plus a **scale factor** that maps the integer back to an approximate float.

Benefits:

- **Smaller models:** less memory to store and move.
- **Faster inference** when memory bandwidth is the bottleneck (which is common during token generation).
- **Cheaper serving:** a bigger model fits on a smaller accelerator, or more requests fit per device.

Cost: **rounding error**, which can reduce quality.

## A worked example (symmetric 8-bit and 4-bit)

Take five weights: `[-1.0, -0.3, 0.0, 0.4, 1.0]`. In **symmetric** quantization, the scale is the largest absolute value divided by the largest integer level.

**8-bit** (integer range −127 to 127), scale = 1 / 127 ≈ 0.00787:

| Original | Divided by scale | Stored integer | Dequantized | Error |
|----------|------------------|----------------|-------------|-------|
| −1.0 | −127.0 | −127 | −1.0000 | 0.0000 |
| −0.3 | −38.1 | −38 | −0.2992 | 0.0008 |
| 0.0 | 0.0 | 0 | 0.0000 | 0.0000 |
| 0.4 | 50.8 | 51 | 0.4016 | 0.0016 |
| 1.0 | 127.0 | 127 | 1.0000 | 0.0000 |

**4-bit** (integer range −7 to 7), scale = 1 / 7 ≈ 0.1429:

| Original | Divided by scale | Stored integer | Dequantized | Error |
|----------|------------------|----------------|-------------|-------|
| −1.0 | −7.0 | −7 | −1.0000 | 0.0000 |
| −0.3 | −2.1 | −2 | −0.2857 | 0.0143 |
| 0.0 | 0.0 | 0 | 0.0000 | 0.0000 |
| 0.4 | 2.8 | 3 | 0.4286 | 0.0286 |
| 1.0 | 7.0 | 7 | 1.0000 | 0.0000 |

Fewer bits mean fewer levels, so larger rounding errors. Real systems use more refined schemes, but this is the core idea.

## Design choices

| Choice | Options | Effect |
|--------|---------|--------|
| **What is quantized** | Weights only; weights and activations; also the KV cache | Weights-only is simplest; more coverage saves more but risks more quality loss |
| **Granularity** | One scale per tensor, per channel, or per small group of weights | Finer groups give better accuracy at a small cost in scale storage |
| **Symmetric or asymmetric** | Zero-centered range or range with an offset | Asymmetric fits skewed data better |
| **Bit width** | 8, 4, or lower | Lower bits save more and lose more |
| **Outlier handling** | Keep a few large values at higher precision | Large outliers otherwise stretch the scale and hurt everyone else |
| **When** | After training, or during training | See below |

## Post-training quantization versus quantization-aware training

- **Post-training quantization (PTQ):** quantize an already trained model, often using a small **calibration set** to choose scales. Cheap and common. Quality loss is usually small at 8 bits and noticeable but often acceptable at 4 bits, depending on the model and task.
- **Quantization-aware training (QAT):** simulate quantization during training so the model learns to tolerate it. Better quality at low bit widths, but needs training effort.

## Quantization and finetuning

- **Quantize a finetuned model for serving.** Finetune in 16-bit, then quantize the result and evaluate it again.
- **Finetune on a quantized base:** keep the frozen base weights in a low-bit format and train small higher-precision adapters on top. This idea (as in **QLoRA**) allows finetuning large models on modest hardware (see [Parameter-Efficient Finetuning](ch07_4_1_parameter_efficient_finetuning.md) and the memory example in [Memory Math](ch07_3_2_memory_math.md)).
- **Do not train directly in very low precision** without a recipe designed for it.

## Evaluating quantized models

Quantization can hurt specific abilities more than average benchmarks show (long reasoning, rare languages, code, precise arithmetic). Always:

1. **Re-run your evaluation set** on the quantized model and compare with the original.
2. Check **latency and throughput** gains on your hardware, since speedups depend on kernel and hardware support.
3. Compare **several bit widths** and pick the smallest that meets your quality bar.
4. Re-check **safety behavior**.

For language-modeling quality, a small rise in perplexity versus the original gives a first signal (see [Perplexity Interpretation and Use Cases](../ch03/ch03_2_5_perplexity_interpretation_and_use_cases.md)), but task evaluation matters more.

## Takeaways

- Quantization stores weights in fewer bits with a scale to map them back, trading rounding error for memory and speed.
- 8-bit is usually safe; 4-bit saves more but needs evaluation; outliers and granularity matter.
- It combines with finetuning: quantize for serving, or finetune adapters on a quantized base.

## Self-check questions

1. Quantize the value 0.4 with a 4-bit symmetric scale of 1/7 and give the error.
2. Why can quantization speed up generation as well as save memory?
3. What is the difference between post-training quantization and quantization-aware training?

## Hands-on tie-in with this roadmap

- [Day 57: Local inference](../../days/day57_day63/day57.md): quantization basics and a local versus API comparison.
- [Day 142: Inference servers](../../days/day141_day147/day142.md): quantization, batching, and KV cache.
- [Day 143: Benchmarking inference](../../days/day141_day147/day143.md): measure quantization effects on throughput and latency.

Next: [Finetuning Techniques](ch07_4_finetuning_techniques.md)

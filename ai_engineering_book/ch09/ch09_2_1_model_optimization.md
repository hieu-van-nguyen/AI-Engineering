# 9.2.1 Model Optimization

[Book index](../../ai_engineering_book.md) · [Inference optimization](ch09_2_inference_optimization.md) · Previous: [Inference Optimization](ch09_2_inference_optimization.md) · Next: [Inference Service Optimization](ch09_2_2_inference_service_optimization.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Learn the techniques that change the model or how it computes, to make each forward pass cheaper, and what each costs in quality.

All numbers are **illustrative arithmetic**. Evaluate every technique on your own tasks.

## Where model costs come from

Recall the bottlenecks ([Inference Overview](ch09_1_1_inference_overview.md)):

- **Weights**: memory to hold them and bandwidth to read them every decode step.
- **KV cache**: grows with context and concurrency.
- **Sequential decoding**: one token per forward pass.
- **Attention**: cost grows with context length.

Model-level techniques attack one or more of these.

## 1. Use a smaller or cheaper model

The simplest optimization is choosing the right-sized model.

- Pick the **smallest model that meets your quality bar** ([Model Selection Workflow](../ch04/ch04_2_1_model_selection_workflow.md)).
- **Distill** a large model's behavior into a smaller one for a narrow task ([Model Distillation](../ch08/ch08_2_4_model_distillation.md)).
- Use **mixture-of-experts** models, where only a subset of parameters is active per token: compute per token falls, though all weights still need memory ([Model Architecture](../ch02/ch02_2_1_model_architecture.md)).

## 2. Quantization

Store (and sometimes compute) weights, activations, or the KV cache in fewer bits ([Quantization](../ch07/ch07_3_4_quantization.md), [Numerical Representations](../ch07/ch07_3_3_numerical_representations.md)).

| Target | Benefit | Caution |
|--------|---------|---------|
| **Weights only** | Smaller memory; faster decode because less data is read each step | Quality can drop at very low bit widths |
| **Weights and activations** | Faster arithmetic where hardware supports low-precision math | Activation outliers make this harder; needs calibration |
| **KV cache** | Fits more concurrent requests or longer contexts | Can hurt long-context accuracy; test |

Example (from the memory arithmetic): a 7-billion-parameter model's weights shrink from 14 GB (16-bit) to 7 GB (8-bit) to 3.5 GB (4-bit), and the best-case single-request decode rate in the bandwidth-bound model rises in proportion (from about 71 to about 143 to about 286 tokens per second at 1,000 GB/s). Real gains depend on hardware and kernels.

Always re-run your evaluation set, including edge cases and safety behavior, on the quantized model.

## 3. Pruning and sparsity

**Pruning** removes weights, neurons, heads, or whole layers that contribute little.

| Type | Idea | Notes |
|------|------|-------|
| **Unstructured** | Zero out individual weights | High compression on paper; speedups need sparse-aware hardware and kernels |
| **Structured** | Remove whole channels, heads, or layers | Real speedups on ordinary hardware; usually needs retraining to recover quality |
| **Layer dropping** | Remove entire layers | Simple; test carefully |

Pruning is less common than quantization for large language models in applications, because quality recovery and hardware support are harder.

## 4. Faster attention computation

Attention can be restructured to reduce memory traffic and cost, without changing the results (or changing them very little).

- **Memory-efficient fused attention kernels** compute attention in tiles that stay in fast on-chip memory, avoiding writing large intermediate matrices. These are standard in modern serving stacks.
- **Multi-query and grouped-query attention** share keys and values across heads, shrinking the KV cache several-fold (for example, 32 to 8 KV heads cuts it to a quarter, as in the overview). These are architectural choices, made when a model is designed or trained, but they affect which model you pick for serving.
- **Sliding-window and sparse attention** limit how far back each token looks, trading some long-range ability for lower cost.
- **Cache compression or eviction** drops or merges less important past tokens; needs evaluation on long-context tasks.

## 5. Kernel and graph optimizations

The same math can run faster with better code:

- **Operator fusion**: combine small operations into one kernel to cut memory round trips.
- **Compilation and graph optimization**: compile the model to hardware-specific code, remove redundant operations.
- **Optimized libraries and runtimes** for your hardware, which serving frameworks typically provide.
- **Lower-level custom kernels** for hot spots, only when profiling shows a real bottleneck.

These do not change outputs (aside from tiny numerical differences) and are often "free" speedups from using a good inference engine.

## 6. Speeding up autoregressive decoding

Decode generates one token per forward pass. Several methods produce **more than one token per pass of the big model**.

### Speculative decoding

1. A small, fast **draft** model proposes several next tokens.
2. The large **target** model verifies them all in **one** forward pass (a parallel operation, like prefill).
3. Accepted tokens are kept; at the first rejection, the target model's own token is used and the process repeats.

With a correct verification scheme, the output distribution matches what the target alone would produce, so quality is preserved in principle; the speedup depends on how often the draft is right.

**Worked example** (simplified model: each drafted token is accepted independently with probability 0.8, and the draft proposes 4 tokens): the expected number of tokens produced per big-model pass is 1 + 0.8 + 0.8² + 0.8³ + 0.8⁴ = (1 − 0.8⁵) / (1 − 0.8) ≈ **3.36**. Real acceptance is not independent and drafting has its own cost, so measured gains are smaller. It works best when the draft model is well matched to the target and the text is predictable.

Variants include **draft-free** approaches that add extra prediction heads to the target model itself, and methods that reuse text from the prompt as the draft (useful when outputs copy from the input, as in editing or retrieval-based answering).

### Parallel and multi-token decoding

Some methods predict several future tokens at once or verify several candidate continuations in a tree. They need models trained or adapted for it.

### Shorter outputs

The most effective decoding speedup may be generating fewer tokens: ask for concise outputs, use structured formats, and set sensible stop conditions and limits ([Day 132: Cost engineering](../../days/day127_day133/day132.md)).

## 7. Reasoning-model costs

Models that produce long hidden reasoning spend most of their time and cost in decode ([Test-Time Compute](../ch02/ch02_4_3_test_time_compute.md)). Options: choose a reasoning budget per request, use a non-reasoning model for easy tasks, or distill reasoning into a smaller model.

## How to choose

| Situation | First things to try |
|-----------|---------------------|
| Weights too large for memory | Quantize weights; smaller model |
| Slow decode at low concurrency | Weight quantization; speculative decoding; smaller model |
| KV cache limits concurrency | KV-cache-efficient architecture (grouped-query attention), cache quantization, shorter contexts |
| Slow prefill on long prompts | Efficient attention kernels; shorter prompts; reuse of shared prefixes (see [Inference Service Optimization](ch09_2_2_inference_service_optimization.md)) |
| High cost for a narrow task | Distill to a small model |
| Need identical quality | Prefer lossless methods: kernels, fusion, compilation, speculative decoding |

**Lossless** methods (kernels, compilation, correct speculative decoding) do not change outputs materially. **Lossy** methods (quantization, pruning, cache compression, distillation) can, so they need evaluation.

## Evaluate every change

1. Run the same evaluation set before and after; include long-context and edge cases.
2. Compare **speed, memory, and cost** under a realistic load ([Inference Performance Metrics](ch09_1_2_inference_performance_metrics.md)).
3. Check **safety and format-following**, which can regress quietly.
4. Keep the previous version for rollback.

## Takeaways

- The cheapest optimization is the right-sized model; distillation and mixture-of-experts help further.
- Quantization is the most widely useful lossy technique; pruning and cache compression need more care.
- Fused attention kernels, grouped-query attention, and compilation cut memory traffic and cache size.
- Speculative decoding yields several tokens per large-model pass, with its gain depending on draft accuracy.
- Separate lossless from lossy changes, and evaluate quality after every lossy one.

## Self-check questions

1. Which techniques are lossless and which are lossy?
2. Compute the expected tokens per target-model pass for acceptance probability 0.8 and 4 drafted tokens, under the independence assumption.
3. Why does grouped-query attention help serving, and when is it decided?
4. Why is generating fewer tokens often the strongest latency lever?

## Hands-on tie-in with this roadmap

- [Day 57: Local inference](../../days/day57_day63/day57.md): quantization basics with a local model.
- [Day 142: Inference servers](../../days/day141_day147/day142.md): quantization, batching, KV cache.
- [Day 143: Benchmarking inference](../../days/day141_day147/day143.md): measure the effect of quantization on throughput and latency.
- [Day 148: Distillation & small models](../../days/day148_day154/day148.md): a cost and latency win from a smaller model.

Next: [Inference Service Optimization](ch09_2_2_inference_service_optimization.md)

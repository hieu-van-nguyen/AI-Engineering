# 9.1.1 Inference Overview

[Book index](../../ai_engineering_book.md) · [Understanding inference optimization](ch09_1_understanding_inference_optimization.md) · Previous: [Understanding Inference Optimization](ch09_1_understanding_inference_optimization.md) · Next: [Inference Performance Metrics](ch09_1_2_inference_performance_metrics.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand how a model produces output at serving time, why the two phases of generation behave differently, and what limits speed.

All numbers below are **illustrative arithmetic** on a hypothetical accelerator, not measurements of real products. Units: 1 GB = 10⁹ bytes.

## Training versus inference

| | Training | Inference |
|--|----------|-----------|
| Goal | Learn weights | Use weights to produce outputs |
| Passes | Forward and backward | Forward only |
| Memory | Weights, gradients, optimizer states, activations ([Memory Math](../ch07/ch07_3_2_memory_math.md)) | Weights, KV cache, working buffers |
| Frequency | Occasional | Continuous, once per request |
| Optimizes for | Throughput and convergence | Latency, throughput, and cost per request |

## The serving system at a glance

```
requests -> scheduler / batcher -> model execution on accelerator(s) -> tokens streamed back
                                      ^ weights in memory + KV cache per request
```

A request is a prompt in and a stream of tokens out. A server handles many requests at the same time and has to decide how to group them for the hardware.

## Two phases of generation

As in [Model Architecture](../ch02/ch02_2_1_model_architecture.md), an autoregressive model generates in two phases:

| Phase | What happens | Nature | Affects |
|-------|--------------|--------|---------|
| **Prefill** | Process all input tokens at once, building the key-value (KV) cache | Highly parallel; limited mostly by **compute** | Time to first token |
| **Decode** | Generate output tokens one at a time, each depending on the previous | Sequential; limited mostly by **memory bandwidth** | Time per output token |

Because decode is one token at a time, each step must read the whole set of weights (and the KV cache) from memory to produce a single token for each request in the batch.

## Compute-bound versus memory-bound

Every operation needs both arithmetic (compute) and data movement (memory). Whichever limit is hit first is the bottleneck.

**Arithmetic intensity** = floating-point operations per byte moved from memory.

- If intensity is **high**, the accelerator's arithmetic units are the limit (compute-bound).
- If intensity is **low**, waiting on memory is the limit (memory-bound).

### Worked example (hypothetical numbers)

A 7-billion-parameter model with 16-bit weights has 14 GB of weights. A rough rule: one token of forward pass costs about 2 × parameters floating-point operations, so about 1.4 × 10¹⁰ per token.

- **Prefill** of a 1,000-token prompt: about 2 × 7 × 10⁹ × 1,000 = 1.4 × 10¹³ operations. On a hypothetical accelerator that sustains 200 × 10¹² operations per second, that is about **0.07 s** of compute.
- **Decode, batch of 1:** each step does 1.4 × 10¹⁰ operations but must read 14 GB of weights. Intensity = 1.4 × 10¹⁰ / 14 × 10⁹ = **1 operation per byte**.
- If the hypothetical accelerator has 1,000 GB/s of memory bandwidth, its "balance point" is 200 × 10¹² / 10¹² = **200 operations per byte**. At intensity 1, decode uses only about 1/200 of the arithmetic capacity, so it is **memory-bound**.
- Time per decode step at batch 1 is at least 14 GB / 1,000 GB/s = **14 ms**, so at most about **71 tokens per second** for that one request, however fast the arithmetic units are.

### Consequences

- **Batching helps decode:** reading the weights once can serve many requests at once, raising intensity. Batch size near the balance point (here, on the order of 200 requests in this idealized model) approaches compute-bound behavior. Real limits (KV cache memory, latency targets) usually stop you earlier.
- **Smaller weights help decode:** quantizing to 8-bit or 4-bit halves or quarters the bytes read per step. In this example, 7 GB gives a 7 ms floor (about 143 tokens per second at batch 1) and 3.5 GB gives 3.5 ms (about 286 tokens per second) ([Quantization](../ch07/ch07_3_4_quantization.md)).
- **Long prompts cost compute in prefill** and **memory in the KV cache**.

## The KV cache

During decode, each new token attends to all earlier tokens. Storing their **keys and values** avoids recomputing them every step. The cache grows with context length and with the number of concurrent requests.

Size per token = 2 (keys and values) × layers × KV heads × head dimension × bytes per value.

Example (hypothetical architecture: 32 layers, 32 KV heads, head dimension 128, 16-bit values):

- Per token: 2 × 32 × 32 × 128 × 2 = **524,288 bytes** (about 0.52 MB).
- One 4,096-token sequence: about **2.15 GB**.
- 32 concurrent such sequences: about **68.7 GB**, more than the weights themselves.

**Grouped or multi-query attention** shares keys and values across attention heads. With 8 KV heads instead of 32 (everything else equal), the per-token cache falls to 131,072 bytes, so one 4,096-token sequence is about **0.54 GB** and 32 sequences about **17.2 GB**. Architecture choices therefore change serving cost directly.

So for serving, accelerator memory is split between **weights** (fixed) and **KV cache** (grows with load). The cache often limits how many requests fit at once.

## Beyond text-only generation

| Model type | Inference notes |
|------------|-----------------|
| **Autoregressive language models** | Prefill plus token-by-token decode, as above |
| **Reasoning models** | Generate long hidden chains of thought, so decode length and cost rise sharply ([Test-Time Compute](../ch02/ch02_4_3_test_time_compute.md)) |
| **Image and video diffusion models** | Many denoising steps per output; cost scales with steps and resolution |
| **Embedding and encoder models** | One forward pass per input; easy to batch |
| **Multimodal models** | Extra encoders turn images or audio into tokens before the language model runs |

Many optimizations in this chapter apply to all of them, but the details differ.

## Computing where you run

| Setting | Notes |
|---------|-------|
| **Hosted API** | You control prompts and parameters; the provider controls the hardware and optimizations |
| **Self-hosted in the cloud or data center** | Full control, full responsibility for utilization and operations |
| **On-device or edge** | Strict memory and power limits; usually small, quantized models |

## Takeaways

- Inference is forward-only and runs continuously, so its cost and latency dominate production.
- Prefill is compute-bound and sets time to first token; decode is memory-bound and sets time per output token.
- The KV cache grows with context and concurrency, and competes with weights for accelerator memory.
- Batching, smaller weights, and cache-efficient architectures are the main levers.

## Self-check questions

1. Why is decode usually memory-bound while prefill is compute-bound?
2. With 14 GB of weights and 1,000 GB/s of bandwidth, what is the best-case single-request token rate?
3. How does using 8 KV heads instead of 32 change the cache size?
4. Why does quantizing weights speed up decode?

## Hands-on tie-in with this roadmap

- [Day 142: Inference servers](../../days/day141_day147/day142.md): GPU memory math, batching, and KV cache.
- [Day 57: Local inference](../../days/day57_day63/day57.md): run a small open model locally and note memory use.

Next: [Inference Performance Metrics](ch09_1_2_inference_performance_metrics.md)

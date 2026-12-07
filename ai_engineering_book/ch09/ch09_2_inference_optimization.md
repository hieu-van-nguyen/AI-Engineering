# 9.2 Inference Optimization

[Book index](../../ai_engineering_book.md) · Previous: [AI Accelerators](ch09_1_3_ai_accelerators.md) · Next: [Model Optimization](ch09_2_1_model_optimization.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Inference can be made faster and cheaper at **three levels**. Work from the cheapest, safest change to the most invasive one.

| Level | What you change | Examples | Risk to quality |
|-------|-----------------|----------|-----------------|
| **Application and prompt** | What you send and ask for | Shorter prompts, shorter outputs, fewer calls, caching and routing at the application layer | Low, if measured |
| **Inference service** | How requests are scheduled and executed | Batching, scheduling, KV-cache management, parallelism, prompt-prefix reuse | None to small |
| **Model** | The model itself | Quantization, distillation, pruning, faster attention, speculative decoding | Small to moderate; measure |

The first level (caching, routing, gateways) belongs to the system architecture covered in the next chapter: see [Step 3. Add Model Router and Gateway](../ch10/ch10_1_3_step_3_add_model_router_and_gateway.md) and [Step 4. Reduce Latency with Caches](../ch10/ch10_1_4_step_4_reduce_latency_with_caches.md). This chapter concentrates on the model and the serving engine.

## Goals and trade-offs

You are always trading among **latency**, **throughput**, **cost**, and **quality**, within a **memory** budget ([Inference Performance Metrics](ch09_1_2_inference_performance_metrics.md)).

```
Measure baseline -> find the bottleneck -> apply one change -> re-measure speed, cost, AND quality
       ^______________________________________________________________|
```

Principles:

1. **Measure first.** Know whether you are limited by prefill, decode, queueing, memory, or the network.
2. **Optimize for your workload**, not for a generic benchmark.
3. **Change one thing at a time** and keep a log.
4. **Always check quality** on your evaluation set after each change.
5. **Prefer simple wins** before complex engineering.

## What this section covers

| Topic | Question |
|-------|----------|
| [Model Optimization](ch09_2_1_model_optimization.md) | How can the model itself be made cheaper to run? |
| [Inference Service Optimization](ch09_2_2_inference_service_optimization.md) | How can the serving system use hardware more efficiently? |

## Self-check questions

1. Why work from application-level changes toward model-level changes?
2. What must you re-measure after every optimization?

## Hands-on tie-in with this roadmap

- [Day 142: Inference servers](../../days/day141_day147/day142.md): batching, KV cache, quantization.
- [Day 143: Benchmarking inference](../../days/day141_day147/day143.md): measure effects before and after.
- [Day 132: Cost engineering](../../days/day127_day133/day132.md): token budgets, model selection, caching, batching, truncation.

Next: [Model Optimization](ch09_2_1_model_optimization.md)

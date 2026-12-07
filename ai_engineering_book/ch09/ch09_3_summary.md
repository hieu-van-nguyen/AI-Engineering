# 9.3 Summary

[Book index](../../ai_engineering_book.md) · Previous: [Inference Service Optimization](ch09_2_2_inference_service_optimization.md) · Next: [Chapter 10: AI Engineering Architecture](../ch10/ch10_1_ai_engineering_architecture.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Chapter 9 in one paragraph

Inference is forward-only, runs continuously, and dominates the cost of popular applications. Generation has a compute-bound prefill phase (setting time to first token) and a memory-bound decode phase (setting time per output token), with a KV cache that grows with context and concurrency. Performance is described by latency percentiles, throughput and goodput, utilization, and cost per token at the target latency, and the hardware that matters is judged by memory capacity and bandwidth, compute, numeric-format support, interconnect, cost, and software ecosystem. Optimization proceeds from the application, to the serving engine, to the model, always measuring quality as well as speed: lossless methods (kernels, compilation, correct speculative decoding) before lossy ones (quantization, pruning, cache compression, distillation), and batching, cache management, and scheduling in the service.

## Recap by section

| Section | Key ideas |
|---------|-----------|
| [Understanding Inference Optimization](ch09_1_understanding_inference_optimization.md) | Why inference cost and latency matter; links to Chapter 7 |
| [Inference Overview](ch09_1_1_inference_overview.md) | Prefill versus decode; compute- versus memory-bound; KV cache sizing |
| [Inference Performance Metrics](ch09_1_2_inference_performance_metrics.md) | TTFT, TPOT, total latency, percentiles, throughput, goodput, MFU, cost per token |
| [AI Accelerators](ch09_1_3_ai_accelerators.md) | CPUs, GPUs, other chips; memory, bandwidth, formats, interconnect; fitting and splitting models |
| [Inference Optimization](ch09_2_inference_optimization.md) | Three levels; measure, change one thing, re-measure including quality |
| [Model Optimization](ch09_2_1_model_optimization.md) | Smaller models, quantization, pruning, efficient attention, kernels, speculative decoding |
| [Inference Service Optimization](ch09_2_2_inference_service_optimization.md) | Continuous batching, chunked prefill, paged and reused KV cache, parallelism, scheduling, autoscaling |

## Ideas to remember

1. Inference is where most ongoing cost lives, so efficiency pays back every day.
2. Prefill is compute-bound (affects TTFT); decode is memory-bound (affects TPOT).
3. Total latency is roughly TTFT plus output length times TPOT; report percentiles, not averages.
4. Batching trades per-user speed for total throughput; goodput counts only requests that meet the SLO.
5. The KV cache competes with weights for memory and limits concurrency; grouped-query attention shrinks it.
6. Memory bandwidth, not just raw compute, bounds decode speed; quantizing weights speeds it up.
7. Judge hardware by fit, latency and throughput on your workload, cost per token, and software support.
8. Shorter prompts and outputs are the cheapest, safest wins.
9. Prefer lossless optimizations first; evaluate quality after every lossy one.
10. Tune with a realistic load test, one change at a time.

## What comes next

Chapter 10 puts the pieces together as a system: adding context, guardrails, a [model router and gateway](../ch10/ch10_1_3_step_3_add_model_router_and_gateway.md), [caches](../ch10/ch10_1_4_step_4_reduce_latency_with_caches.md), and agent patterns; then monitoring and observability, pipeline orchestration, and collecting and acting on user feedback.

## Self-check questions (whole chapter)

1. For a model and hardware of your choice, estimate weight memory, KV cache per request, and the best-case decode rate, stating all assumptions.
2. Explain how you would find out whether a slow endpoint is limited by queueing, prefill, or decode.
3. Propose three optimizations for a chatbot with a long fixed system prompt, and say how you would verify quality did not drop.
4. Describe when you would choose quantization, distillation, or speculative decoding.

## Hands-on tie-in with this roadmap

- [Day 142: Inference servers](../../days/day141_day147/day142.md) and [Day 143: Benchmarking inference](../../days/day141_day147/day143.md): serve and benchmark an open model.
- [Day 132: Cost engineering](../../days/day127_day133/day132.md): a cost model of levers and savings.
- [Day 133: Load testing](../../days/day127_day133/day133.md): p50, p95, and p99 under load.

Next: [Chapter 10: AI Engineering Architecture](../ch10/ch10_1_ai_engineering_architecture.md).

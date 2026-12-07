# 9.2.2 Inference Service Optimization

[Book index](../../ai_engineering_book.md) · [Inference optimization](ch09_2_inference_optimization.md) · Previous: [Model Optimization](ch09_2_1_model_optimization.md) · Next: [Summary](ch09_3_summary.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Learn how the serving system (the engine around the model) schedules requests and manages memory to use the hardware well, usually without changing model outputs.

All numbers are **illustrative arithmetic**. Application-level caching, routing between models, and gateways are part of the wider system architecture and are only mentioned here; see [Step 3. Add Model Router and Gateway](../ch10/ch10_1_3_step_3_add_model_router_and_gateway.md) and [Step 4. Reduce Latency with Caches](../ch10/ch10_1_4_step_4_reduce_latency_with_caches.md).

## What the serving engine must do

Many requests arrive at random times, with different prompt and output lengths, and all compete for one accelerator's compute and memory. The engine decides **what to run together, when, and where the memory goes**.

## 1. Batching

Running several requests together raises throughput, because the weights are read once per step for the whole batch (see [Inference Overview](ch09_1_1_inference_overview.md)).

| Strategy | How it works | Drawback |
|----------|--------------|----------|
| **Static batching** | Collect a fixed group, run until **all** finish | Short requests wait for the longest; hardware sits idle as requests finish |
| **Dynamic batching** | Wait a short time to group arrivals, then run | Adds waiting time; still ends when the slowest finishes |
| **Continuous (in-flight) batching** | Add new requests and remove finished ones **at every decode step** | Needs a smarter scheduler; the standard in modern engines |

### Worked example: waste in static batching

Four requests produce 10, 50, 100, and 200 tokens. Static batching runs 200 steps for all four slots: 4 × 200 = 800 token-slots, of which only 10 + 50 + 100 + 200 = 360 are useful, or **45%**. Continuous batching refills a slot as soon as its request ends, so far more of the capacity does useful work. (Hypothetical lengths.)

### Batch size and latency

Bigger batches raise throughput but also raise TPOT and TTFT. Set limits on batch size and queueing time based on your latency targets, and choose the point on the throughput–latency curve that meets them at the lowest cost ([Inference Performance Metrics](ch09_1_2_inference_performance_metrics.md)).

## 2. Separating prefill and decode

Prefill is compute-heavy and bursty; decode is memory-bound and steady. Mixing them on one device can make decode steps stall behind a long prefill, spiking TPOT.

| Technique | Idea |
|-----------|------|
| **Chunked prefill** | Split long prompts into chunks interleaved with decode steps, keeping TPOT smooth |
| **Prefill and decode disaggregation** | Run prefill and decode on **separate pools of hardware**, each sized and tuned for its phase, and transfer the KV cache between them |
| **Priority scheduling** | Prefer short or latency-sensitive requests |

Disaggregation can improve both TTFT and TPOT targets at once, at the cost of moving the cache and more operational complexity.

## 3. KV cache management

The cache often limits concurrency, so how it is stored matters.

| Technique | Idea |
|-----------|------|
| **Paged cache** | Store the cache in small fixed-size blocks, allocated on demand (like virtual memory pages), avoiding the waste of reserving the maximum length for every request |
| **Prefix (prompt) cache reuse** | If many requests share the same beginning (a system prompt, a long document, few-shot examples), compute its KV cache once and reuse it, skipping most of the prefill |
| **Cache quantization or compression** | Smaller entries per token ([Model Optimization](ch09_2_1_model_optimization.md)) |
| **Offloading** | Move idle cache to slower memory and bring it back when needed |
| **Eviction policies** | Decide what to drop when memory is full |

### Worked example: prefix reuse

A prompt has a shared prefix of 3,000 tokens (instructions and a document) and 200 new tokens per request. With reuse, 3,000 / 3,200 = **93.75%** of the prompt's prefill work can be skipped on later requests, which cuts TTFT and compute for that portion. Design prompts so that **stable content comes first and variable content last** to benefit ([Organize and Version Prompts](../ch05/ch05_2_7_organize_and_version_prompts.md)). Some providers expose this as prompt caching with discounted pricing for cached tokens; check current provider terms ([Day 123: Caching](../../days/day120_day126/day123.md)).

## 4. Parallelism across devices

When a model or its cache does not fit on one device, or you need lower latency or higher throughput ([AI Accelerators](ch09_1_3_ai_accelerators.md)):

- **Tensor parallelism** splits matrices across devices (lower latency, needs fast links).
- **Pipeline parallelism** splits layers into stages (fits huge models, adds delay).
- **Replica parallelism** runs several copies and spreads requests across them (throughput and availability).
- **Expert parallelism** places experts of a mixture-of-experts model on different devices.

Use the fewest devices that meet your targets; communication costs grow with more.

## 5. Scheduling, queueing, and admission control

- **Queue limits and timeouts** keep overload from collapsing latency for everyone.
- **Request prioritization**: interactive traffic before batch jobs.
- **Admission control and load shedding**: refuse or defer work when over capacity, rather than serving everything slowly.
- **Fair sharing** among tenants or models.
- **Length-aware scheduling**: use predicted or maximum output length when estimating memory needs.
- **Cancellation**: stop generating when the client disconnects, so capacity is not wasted.

## 6. Autoscaling and capacity planning

- **Scale replicas with load**, using signals like queue length, KV-cache usage, or tokens per second, not just CPU.
- **Warm-up time is long**: loading large weights takes time, so scale ahead of demand or keep a warm pool.
- **Mix capacity types**: reserved capacity for baseline, burst capacity for peaks, and lower-priority batch work scheduled into idle time.
- **Right-size hardware** to the model and workload.
- **Multi-model hosting**: share hardware among small or rarely used models, or swap adapters on one base model ([Parameter-Efficient Finetuning](../ch07/ch07_4_1_parameter_efficient_finetuning.md)).

## 7. Streaming and perceived latency

- **Stream tokens** to the user as they are generated, so the experience tracks TTFT and TPOT rather than total time ([Day 122: Robust API layer](../../days/day120_day126/day122.md)).
- **Keep connections healthy**: timeouts, backpressure, and graceful handling of disconnects.
- **Parallelize independent steps** in a pipeline (retrieval, guardrails, tool calls) and avoid unnecessary sequential calls.

## 8. Reducing work at the request level

Cheap, quality-safe wins before touching infrastructure:

- **Shorter prompts**: trim context, summarize history, retrieve less but better.
- **Shorter outputs**: ask for concise answers, set maximum token limits and stop sequences.
- **Fewer calls**: combine steps where possible; avoid redundant calls.
- **Batch APIs for offline work**, where the provider offers a discount for relaxed deadlines.

Application-level response caching and routing requests to smaller models are covered in [Step 4. Reduce Latency with Caches](../ch10/ch10_1_4_step_4_reduce_latency_with_caches.md) and [Step 3. Add Model Router and Gateway](../ch10/ch10_1_3_step_3_add_model_router_and_gateway.md); the roadmap covers them in [Day 123: Caching](../../days/day120_day126/day123.md) and [Day 124: Model routing & fallbacks](../../days/day120_day126/day124.md).

## 9. Serving frameworks

Open-source serving engines bundle many of the above (continuous batching, paged cache, prefix reuse, parallelism, quantization support, streaming APIs). Hosted inference providers offer them as a service. Compare current options on your workload, and read their documentation for supported models and features; they change quickly ([Day 142: Inference servers](../../days/day141_day147/day142.md)).

## 10. Observability for serving

Track continuously: TTFT, TPOT, and total latency percentiles; queue depth; batch size; KV-cache utilization; tokens per second; accelerator memory and utilization; error and timeout rates; cost per million tokens. Alert on SLO breaches ([Day 129: Metrics & SLOs](../../days/day127_day133/day129.md)).

## A tuning loop

```
1. Load test with a realistic workload (lengths, arrival pattern, concurrency)
2. Find the bottleneck: queueing? prefill? decode? cache memory? network?
3. Change ONE setting or technique
4. Re-measure latency percentiles, throughput, goodput, cost, and quality
5. Keep it if the SLO is met more cheaply; otherwise revert
```

## Takeaways

- Continuous batching, chunked prefill, and (at scale) prefill/decode disaggregation raise throughput while protecting latency.
- Paged KV cache, prefix reuse, and cache compression stretch accelerator memory; put stable prompt content first to benefit.
- Parallelism fits large models; scheduling, admission control, and autoscaling keep service stable and economical.
- Cheapest wins are at the request level: shorter prompts and outputs, fewer calls, streaming.
- Tune with a load test and one change at a time, watching latency percentiles, goodput, cost, and quality.

## Self-check questions

1. Why does continuous batching beat static batching when output lengths vary?
2. How does prefix reuse reduce TTFT, and how should you order a prompt to exploit it?
3. What problem does chunked prefill solve?
4. Name three signals you could autoscale on besides CPU.

## Hands-on tie-in with this roadmap

- [Day 142: Inference servers](../../days/day141_day147/day142.md): batching, KV cache, serving an open model.
- [Day 143: Benchmarking inference](../../days/day141_day147/day143.md): throughput versus latency and batch size.
- [Day 133: Load testing](../../days/day127_day133/day133.md): k6 or Locust with p50, p95, and p99.
- [Day 123: Caching](../../days/day120_day126/day123.md) and [Day 124: Model routing & fallbacks](../../days/day120_day126/day124.md): application-level levers.

Next: [Summary](ch09_3_summary.md)

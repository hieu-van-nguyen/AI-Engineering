# 9.1.2 Inference Performance Metrics

[Book index](../../ai_engineering_book.md) · [Understanding inference optimization](ch09_1_understanding_inference_optimization.md) · Previous: [Inference Overview](ch09_1_1_inference_overview.md) · Next: [AI Accelerators](ch09_1_3_ai_accelerators.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Know which numbers describe inference performance, how they relate, and how to report them honestly. The basic latency definitions also appear in [Cost and Latency](../ch04/ch04_1_4_cost_and_latency.md); this note goes deeper into serving-side measurement.

All figures are **illustrative arithmetic**, not benchmarks.

## Latency metrics

| Metric | Meaning | Mostly driven by |
|--------|---------|------------------|
| **Time to first token (TTFT)** | Delay from request to the first output token | Queueing, prompt length (prefill), network |
| **Time per output token (TPOT)** | Average gap between subsequent output tokens (also called inter-token latency) | Decode speed, batch size, model size, memory bandwidth |
| **Total latency** | Time to finish the whole response | Roughly TTFT + output length × TPOT |
| **Queue time** | Waiting before processing starts | Load, scheduling |
| **End-to-end latency** | What the user sees, including network, retrieval, tools, and post-processing | Whole system |

### Worked example

TTFT = 0.4 s, TPOT = 0.03 s, output length = 200 tokens.

- Total latency ≈ 0.4 + 200 × 0.03 = **6.4 s**.
- Generation speed seen by the user ≈ 1 / 0.03 ≈ **33 tokens per second**, which is faster than most people read, so streaming feels responsive after the first token.

If the same request returned a 20-token answer, total latency would be 0.4 + 20 × 0.03 = **1.0 s**: output length is a latency lever (see [Inference Service Optimization](ch09_2_2_inference_service_optimization.md)).

### Use percentiles, not averages

Averages hide slow requests. Report **p50, p95, and p99** for TTFT, TPOT, and total latency. A system with a good average and a terrible p99 still frustrates a noticeable share of users, and the tail is where queueing and long requests show up.

### Latency targets differ by use case

| Use case | What matters most |
|----------|-------------------|
| Interactive chat with streaming | TTFT and steady TPOT |
| Autocomplete and code suggestions | Very low TTFT |
| Voice assistants | End-to-end latency; first audio quickly |
| Agents with many steps | Total latency across all calls |
| Batch or offline jobs | Throughput and cost, not latency |

## Throughput metrics

| Metric | Meaning |
|--------|---------|
| **Tokens per second (TPS)** | Total output (and sometimes input) tokens produced per second across all requests |
| **Requests per second (RPS)** | Completed requests per second |
| **Per-user tokens per second** | 1 / TPOT; the speed one user experiences |
| **Goodput** | Throughput of requests that **meet the latency targets (SLOs)**; the useful part of throughput |

Throughput counts the whole server; latency counts a single user. They trade off.

### Worked example: batching trade-off

| Batch size | TPOT | Per-user tokens per second | Total tokens per second |
|-----------|------|----------------------------|-------------------------|
| 1 | 0.02 s | 50 | 50 |
| 32 | 0.03 s | 33.3 | 1,066.7 |

Moving from batch 1 to batch 32 slows each user (50 to 33 tokens per second) but raises total throughput more than twenty-fold, so cost per token drops sharply. Choosing the batch size is choosing a point on this curve. (Hypothetical values.)

### Goodput example

Of 1,000 requests in a test, 920 meet the agreed latency target. Goodput is 92% of the request rate. A configuration with higher raw throughput but only 70% within target has worse goodput, which is what users and the business feel.

## Utilization metrics

| Metric | Meaning | Notes |
|--------|---------|-------|
| **Compute utilization** | How busy the accelerator's arithmetic units are | Naive "GPU utilization" readings can report busy time without saying how much of the arithmetic capacity was used |
| **Model FLOPs utilization (MFU)** | Achieved floating-point operations divided by the hardware's peak | A better measure of efficiency |
| **Memory bandwidth utilization (MBU)** | Achieved memory traffic divided by peak bandwidth | Relevant for decode, which is memory-bound |
| **Memory usage** | Share of accelerator memory occupied by weights, KV cache, and buffers | Limits concurrency |

### Worked example: MFU

A 7-billion-parameter model costs about 1.4 × 10¹⁰ operations per generated token. If a server produces 2,000 tokens per second, it performs about 2.8 × 10¹³ operations per second. On a hypothetical accelerator with 200 × 10¹² peak operations per second, MFU is 0.14, or **14%**. Low MFU in decode is normal because decode is memory-bound; it is a prompt to look at memory bandwidth and batching, not necessarily a fault.

## Cost metrics

| Metric | How to compute |
|--------|----------------|
| **Cost per token** | Accelerator cost per hour ÷ tokens produced per hour |
| **Cost per request** | Cost per token × tokens per request, plus other overheads |
| **Cost at your target latency** | The cost of the configuration that actually meets your SLO, not the cheapest raw configuration |

Example with cost units (not real prices): an accelerator costing 10 units per hour that produces 1,000 tokens per second yields 3.6 million tokens per hour, so about **2.78 units per million tokens**. Doubling throughput at the same hourly cost halves it.

For hosted APIs, cost is typically per input and output token, so shorter prompts and outputs lower cost directly ([Day 132: Cost engineering](../../days/day127_day133/day132.md)).

## Quality is a metric too

Optimization can change outputs. Always track quality on your evaluation set alongside speed and cost ([Step 3. Define Evaluation Methods and Data](../ch04/ch04_3_3_step_3_define_evaluation_methods_and_data.md)). A change that is 30% faster but 5 points worse may or may not be acceptable; decide with data.

## How to measure well

1. **Use a realistic workload**: prompt and output length distributions, request arrival patterns, and concurrency like production.
2. **Warm up** before measuring, and run long enough to capture steady state and variation.
3. **Report percentiles**, not just averages.
4. **Record hardware, software version, precision, batch settings, and prompt lengths** with each result.
5. **Compare configurations under the same load and the same SLO.**
6. **Load test to find the knee**: increase concurrency until latency rises sharply ([Day 133: Load testing](../../days/day127_day133/day133.md)).
7. **Be wary of vendor figures** that omit prompt length, output length, batch size, or percentile.

## Takeaways

- Latency: TTFT, TPOT, total latency (about TTFT + output length × TPOT), measured in percentiles.
- Throughput: tokens or requests per second; goodput counts only those meeting the SLO.
- Utilization (MFU, MBU, memory use) explains efficiency; cost per token at the target latency drives decisions.
- Batching trades per-user speed for total throughput; always check quality too.

## Self-check questions

1. TTFT is 0.5 s, TPOT is 0.04 s, and output is 100 tokens. What is the total latency?
2. Why is p99 more informative than the mean for user experience?
3. What is goodput and why can it differ from throughput?
4. Why might a low MFU be normal during decode?

## Hands-on tie-in with this roadmap

- [Day 129: Metrics & SLOs](../../days/day127_day133/day129.md): TTFT, total latency, token usage, and cost per request.
- [Day 143: Benchmarking inference](../../days/day141_day147/day143.md): a benchmark table across batch sizes and quantization.
- [Day 133: Load testing](../../days/day127_day133/day133.md): p50, p95, and p99 under load.

Next: [AI Accelerators](ch09_1_3_ai_accelerators.md)

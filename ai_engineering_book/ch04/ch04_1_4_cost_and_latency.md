# 4.1.4 Cost and Latency

[Book index](../../ai_engineering_book.md) · [Evaluation criteria](ch04_1_evaluation_criteria.md) · Previous: [Instruction-Following Capability](ch04_1_3_instruction_following_capability.md) · Next: [Model Selection](ch04_2_model_selection.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Measure the practical costs of running a model so quality is never judged in isolation. How to set targets and tie them to business goals is in [Setting Expectations](../ch01/ch01_6_2_setting_expectations.md); this note covers what to measure and how.

## Why quality alone is not enough

The best model on quality may be too slow for an interactive product or too expensive at your volume. A slightly weaker model that meets the quality bar at a fraction of the cost and delay is often the right choice. So cost and latency are evaluation criteria, measured with the same care.

## Latency metrics

| Metric | Meaning | Why it matters |
|--------|---------|----------------|
| **Time to first token (TTFT)** | Delay before output starts appearing | Perceived responsiveness in streamed chat |
| **Time per output token (TPOT)** | Speed of generation after the first token | Reading and streaming experience |
| **Total latency** | Time to complete the response | Roughly TTFT plus output length × TPOT |
| **Throughput** | Requests or tokens handled per second | Capacity and cost efficiency |
| **Percentiles (p50, p95, p99)** | Typical and tail latency | Tail latency drives complaints and timeouts |

Remember the two phases of generation ([Model Architecture](../ch02/ch02_2_1_model_architecture.md)): long prompts increase TTFT; long outputs increase total time. Streaming improves perceived speed even when total time is unchanged.

## Cost metrics

- **Hosted models:** typically billed by **input tokens** and **output tokens**, often at different rates. Check the provider's current pricing and record the date.

```
cost per request = input_tokens × input_price + output_tokens × output_price
```

- **Self-hosted models:** cost comes from hardware (or rented compute), idle capacity, engineering, and operations. Cost per request depends on **utilization** and throughput.
- **Total cost** also includes retrieval and embedding calls, retries, guardrails and judges, logging, and evaluation runs.

### Things that silently raise cost
- Long system prompts and retrieved context repeated on every call.
- Reasoning or "thinking" tokens and multi-sample techniques (see [Test Time Compute](../ch02/ch02_4_3_test_time_compute.md)).
- Retries after failures or invalid output.
- Agents that loop through many steps.

## Measure it properly

- Test with **realistic prompts and output lengths**, not toy inputs.
- Measure under **realistic concurrency**: latency grows when the system is busy; rate limits matter.
- Record **percentiles**, not just averages.
- Compute **cost per successful task** (including retries and failed attempts), not only per request.
- Include **all components**, not just the main model call.

## Trade-offs

| Lever | Effect |
|-------|--------|
| Smaller or distilled model | Lower cost and latency; may lose quality |
| Shorter prompts and context | Lower cost and TTFT; may lose information |
| Caching | Large savings for repeated prefixes or identical requests |
| Batching and quantization (self-hosted) | Better throughput; possible small quality effects |
| Routing easy queries to cheap models | Savings; needs a good router and evaluation |
| Streaming | Better perceived latency; no change in total cost |

Evaluate each change on **quality and cost together**, on the same test set.

## Takeaways

- Treat latency and cost as first-class criteria with defined metrics and percentiles.
- Measure with realistic loads, over the whole system, and per successful task.
- Judge every optimization on both quality and cost.

## Self-check questions

1. Write the formula for cost per request with token pricing.
2. Why is p95 latency more informative than the average?
3. List three hidden sources of cost in an AI application.

## Hands-on tie-in with this roadmap

- [Day 9: First API call](../../days/day8_day14/day9.md): measure latency and tokens for two providers.
- [Day 13: Streaming & errors](../../days/day8_day14/day13.md): streaming, timeouts, and retries.
- [Day 129: Metrics & SLOs](../../days/day127_day133/day129.md): TTFT, total latency, token usage, and cost per request.
- [Day 132: Cost engineering](../../days/day127_day133/day132.md): token budgets, caching, and routing.
- [Day 133: Load testing](../../days/day127_day133/day133.md): p50/p95/p99 under load.

Next: [Model Selection](ch04_2_model_selection.md)

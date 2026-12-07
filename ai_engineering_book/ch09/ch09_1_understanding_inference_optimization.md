# 9.1 Understanding Inference Optimization

[Book index](../../ai_engineering_book.md) · Previous: [Chapter 8 Summary](../ch08/ch08_4_summary.md) · Next: [Inference Overview](ch09_1_1_inference_overview.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

A model is only useful if people can run it fast enough and cheaply enough. **Inference** is the act of running a trained model to produce outputs, and **inference optimization** is the work of making that faster, cheaper, or both, without losing the quality you need. Before optimizing anything, you need three foundations: how inference actually works, what to measure, and what hardware it runs on.

## Why it matters

| Concern | Link to inference |
|---------|-------------------|
| **User experience** | Slow first tokens or slow generation makes products feel broken |
| **Cost** | For popular applications, inference is usually the largest ongoing cost; training is a one-time (or occasional) cost |
| **Feasibility** | Some applications (real-time voice, interactive agents, on-device use) only work under tight latency or memory budgets |
| **Scale** | Serving many users at once needs efficient use of scarce accelerators |
| **Quality trade-offs** | Faster or cheaper methods can lower quality, so you must measure both sides ([Cost and Latency](../ch04/ch04_1_4_cost_and_latency.md)) |

If you use a model through a provider's API, the provider handles most of this and you pay through price and latency. If you host models yourself, you own these problems ([Model Build Versus Buy](../ch04/ch04_2_2_model_build_versus_buy.md)). Either way, understanding it helps you choose models, design prompts, and read vendor claims critically.

## Where this chapter sits

In the AI stack from Chapter 1, inference optimization lives in the **model development** and **infrastructure** layers ([Three Layers of the AI Stack](../ch01/ch01_7_1_three_layers_of_the_ai_stack.md)). It builds directly on Chapter 7: memory arithmetic, numeric formats, and quantization ([Memory Bottlenecks](../ch07/ch07_3_memory_bottlenecks.md)).

## What this section covers

| Topic | Question |
|-------|----------|
| [Inference Overview](ch09_1_1_inference_overview.md) | What happens when a model generates text, and where are the bottlenecks? |
| [Inference Performance Metrics](ch09_1_2_inference_performance_metrics.md) | What do latency, throughput, utilization, and cost mean, and how do they trade off? |
| [AI Accelerators](ch09_1_3_ai_accelerators.md) | What hardware runs inference, and which of its properties matter? |

## Self-check questions

1. Why is inference often the dominant cost for a popular application?
2. If you only call a hosted API, why is it still useful to understand inference?

## Hands-on tie-in with this roadmap

- [Day 142: Inference servers](../../days/day141_day147/day142.md): serve an open model and do GPU memory math.
- [Day 143: Benchmarking inference](../../days/day141_day147/day143.md): measure throughput versus latency.

Next: [Inference Overview](ch09_1_1_inference_overview.md)

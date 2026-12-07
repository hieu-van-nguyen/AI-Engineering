# 9.1.3 AI Accelerators

[Book index](../../ai_engineering_book.md) · [Understanding inference optimization](ch09_1_understanding_inference_optimization.md) · Previous: [Inference Performance Metrics](ch09_1_2_inference_performance_metrics.md) · Next: [Inference Optimization](ch09_2_inference_optimization.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand what hardware runs AI workloads, which of its properties matter for inference, and how to choose among options. This note deliberately gives **no specific product specifications**, since hardware changes quickly; check current vendor documentation.

## Why special hardware

Neural networks are dominated by large matrix multiplications, which are highly parallel. A general-purpose CPU has a few powerful cores; an **accelerator** has thousands of simpler units arranged to do many multiply-adds at once, plus fast memory to feed them.

| Processor type | Strength | Typical role |
|----------------|----------|--------------|
| **CPU** | Flexibility, control logic, large and cheap memory | Preprocessing, orchestration, small models, some on-device use |
| **GPU** | Massive parallelism, mature software ecosystem | Dominant for training and inference |
| **Other AI chips** (tensor or neural processing units, custom accelerators) | Designed for matrix math and efficiency, sometimes inference-specific | Cloud services, edge devices, and specialized deployments |
| **Edge and mobile processors** | Low power, on-device | Local assistants, cameras, phones |

Different families have different software stacks, so portability and tooling support matter as much as raw speed.

## The properties that matter

| Property | Why it matters for inference |
|----------|------------------------------|
| **Memory capacity** | Must hold weights plus KV cache; decides model size and concurrency ([Memory Math](../ch07/ch07_3_2_memory_math.md)) |
| **Memory bandwidth** | Limits decode speed, since each step reads the weights (see [Inference Overview](ch09_1_1_inference_overview.md)) |
| **Compute throughput** | Limits prefill and large-batch decode; depends on number format (lower precision usually runs faster where supported) |
| **Supported numeric formats** | Native support for 16-bit, 8-bit, 4-bit, or other formats determines which quantization gives real speedups ([Numerical Representations](../ch07/ch07_3_3_numerical_representations.md)) |
| **Interconnect** | Speed of links between accelerators matters when a model spans several devices |
| **Power and cooling** | Limits density in a data center, and battery life on devices |
| **Cost and availability** | Price per hour or per unit, and whether you can actually get it |
| **Software ecosystem** | Drivers, compilers, kernels, and serving frameworks that make the hardware usable |

A useful summary number is the **balance point**: peak compute divided by memory bandwidth (operations per byte). Workloads with arithmetic intensity below it are memory-bound; above it, compute-bound. Decode usually falls well below it, which is why bandwidth is so important for serving.

### Memory hierarchy

Accelerators have several levels of memory, from small and extremely fast on-chip storage to larger, slower off-chip memory. Many speed optimizations (for example, fused kernels and memory-efficient attention) work by **keeping data in the fast levels and moving it less**.

## Fitting a model on the hardware

1. Compute weight memory from parameters and precision.
2. Add KV cache for your target context length and concurrency.
3. Add buffers and framework overhead, with headroom.
4. If it does not fit, apply levers: **quantize**, **use a smaller model**, **shorten context**, **share cache across requests**, or **split the model across devices**.

### Splitting across devices

| Strategy | What is split | Trade-off |
|----------|---------------|-----------|
| **Tensor parallelism** | Individual matrices across devices | Lower latency per request, needs fast interconnect |
| **Pipeline parallelism** | Layers across devices in stages | Scales to very large models, adds pipeline delays |
| **Data (replica) parallelism** | Full copies of the model, different requests | Raises throughput; each copy must fit one device or group |
| **Expert parallelism** | Experts of a mixture-of-experts model across devices | Matches the sparse architecture; needs routing traffic |

More devices mean more communication overhead and more failure modes, so use the smallest setup that meets targets.

## Choosing hardware

Ask in this order:

1. **Does the model (plus cache) fit** at the precision you need?
2. **Does it meet the latency and throughput targets** in a benchmark with your workload?
3. **What is the cost per million tokens at that target?** (Include utilization: idle hardware still costs money.)
4. **Is the software stack supported** for your model and serving framework?
5. **Can you get it, and operate it?** Availability, region, and operational skills.
6. **Does it satisfy data and compliance needs?**

Often the practical question is **buy versus rent versus use an API**; do the break-even calculation with your real traffic ([Day 144: Build vs buy](../../days/day141_day147/day144.md)).

## Utilization is the hidden cost driver

An accelerator is billed whether or not it is busy. A system that serves traffic only part of the time wastes money; strategies include **autoscaling**, **sharing one fleet across models or tenants**, **batching offline work into idle periods**, and **right-sizing** the hardware to the model. Measure utilization (see [Inference Performance Metrics](ch09_1_2_inference_performance_metrics.md)) before buying more hardware.

## Takeaways

- Accelerators run the matrix math of neural networks in parallel; GPUs dominate, with other AI chips and edge processors in particular niches.
- For inference, memory capacity and bandwidth, compute, supported formats, interconnect, power, cost, and software support all matter.
- Fit weights plus KV cache first, then check latency, throughput, and cost per token on your own workload.

## Self-check questions

1. Which hardware property most directly limits single-request decode speed?
2. Why does the software ecosystem matter when choosing hardware?
3. Name two ways to fit a model that is too large for one device.
4. Why can idle accelerators dominate cost?

## Hands-on tie-in with this roadmap

- [Day 142: Inference servers](../../days/day141_day147/day142.md): GPU memory math and serving an open model.
- [Day 144: Build vs buy](../../days/day141_day147/day144.md): break-even between API and self-hosted.
- [Day 126: Containers & Kubernetes](../../days/day120_day126/day126.md): deploying and autoscaling services.

Next: [Inference Optimization](ch09_2_inference_optimization.md)

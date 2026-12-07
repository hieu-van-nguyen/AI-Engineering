# 7.3.2 Memory Math

[Book index](../../ai_engineering_book.md) · [Memory bottlenecks](ch07_3_memory_bottlenecks.md) · Previous: [Backpropagation and Trainable Parameters](ch07_3_1_backpropagation_and_trainable_parameters.md) · Next: [Numerical Representations](ch07_3_3_numerical_representations.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Estimate the memory needed to run and to train a model, so you can judge feasibility before spending money.

All figures below are **illustrative arithmetic**, not measurements. Real frameworks add overhead and differ in what they keep in which format. Treat the results as lower bounds and verify on your own setup. Units: 1 GB = 10⁹ bytes.

## The basic unit: bytes per parameter

```
memory = number of values × bytes per value
```

Bytes per value depend on the number format (see [Numerical Representations](ch07_3_3_numerical_representations.md)): 4 bytes for 32-bit floats, 2 bytes for 16-bit floats, 1 byte for 8-bit values, 0.5 bytes for 4-bit values.

## Inference memory

For serving, the main items are the **weights** plus the **key-value cache** and working buffers (the cache grows with context length and the number of concurrent requests; see [Model Architecture](../ch02/ch02_2_1_model_architecture.md)).

```
weight memory ≈ parameters × bytes per parameter
```

Example for a 7-billion-parameter model:

| Format | Bytes per parameter | Weight memory |
|--------|---------------------|---------------|
| 32-bit float | 4 | 28 GB |
| 16-bit float | 2 | 14 GB |
| 8-bit integer | 1 | 7 GB |
| 4-bit integer | 0.5 | 3.5 GB |

The KV cache and buffers come on top, so plan headroom.

## Training memory

Training holds four groups (see [Backpropagation and Trainable Parameters](ch07_3_1_backpropagation_and_trainable_parameters.md)). **State the precision of each**, because it varies by setup.

### Example A: simplified, everything in 16-bit, Adam-style optimizer

For the 7-billion-parameter model with all parameters trainable:

| Item | Values | Bytes each | Memory |
|------|--------|-----------|--------|
| Weights | 7B | 2 | 14 GB |
| Gradients | 7B | 2 | 14 GB |
| Optimizer states (2 per parameter) | 14B | 2 | 28 GB |
| **Subtotal (before activations)** | | | **56 GB** |

### Example B: common mixed-precision setup

Many training recipes compute in 16-bit but keep **a 32-bit master copy of the weights and 32-bit optimizer states** for numerical stability:

| Item | Precision | Memory for 7B parameters |
|------|-----------|--------------------------|
| Working weights | 16-bit (2 bytes) | 14 GB |
| Gradients | 16-bit (2 bytes) | 14 GB |
| Master weights | 32-bit (4 bytes) | 28 GB |
| Optimizer states (2 per parameter) | 32-bit (8 bytes total) | 56 GB |
| **Subtotal (before activations)** | | **112 GB**, about 16 bytes per parameter |

So the same model can need **56 GB or 112 GB** before activations depending on precision choices. Always check which one your framework uses.

### Activations

Activation memory depends on **batch size, sequence length, hidden size, and number of layers**, and on whether you use **gradient checkpointing**. It is hard to compute by hand; measure it by running a few steps and watching peak memory, then adjust batch size and sequence length.

## Example C: parameter-efficient finetuning (LoRA)

Freeze the base weights and train a small set of added parameters. Suppose the trainable parameters are 0.1% of the total.

| Item | Calculation | Memory |
|------|-------------|--------|
| Frozen base weights, 16-bit | 7B × 2 bytes | 14 GB |
| Trainable parameters | 7B × 0.001 = 7 million | tiny |
| Their gradients, optimizer states, and master copies, at 16 bytes per trainable parameter | 7M × 16 bytes | about 0.11 GB |
| **Subtotal (before activations)** | | **about 14.1 GB** |

Compared with 56 or 112 GB, the saving comes almost entirely from **not storing gradients and optimizer states for the frozen weights**. The frozen weights themselves still take 14 GB.

## Example D: LoRA on a quantized base (QLoRA-style)

Store the frozen base weights in 4 bits and train 16-bit adapters:

| Item | Calculation | Memory |
|------|-------------|--------|
| Frozen base weights, 4-bit | 7B × 0.5 bytes | 3.5 GB (plus a small overhead for quantization constants) |
| Adapter training state | about 0.11 GB as above | about 0.11 GB |
| **Subtotal (before activations)** | | **about 3.6 GB plus overhead** |

See [Quantization](ch07_3_4_quantization.md).

## Quick estimation recipe

1. Count **total parameters** and **trainable parameters**.
2. Choose formats for weights, gradients, master copies, and optimizer states.
3. Compute `weights + gradients + master weights + optimizer states`.
4. Add **activation memory**, estimated by measuring peak memory on a short run.
5. Add **headroom** for the framework, fragmentation, and checkpoints.
6. Compare with the memory of the accelerators available; if it does not fit, apply the levers in [Memory Bottlenecks](ch07_3_memory_bottlenecks.md).

## Beyond one device

If a model does not fit on one accelerator, training can be **distributed**:

- **Data parallelism:** each device holds a full copy and processes different batches.
- **Sharding of weights, gradients, and optimizer states** across devices, so each holds a slice.
- **Model (tensor or pipeline) parallelism:** split layers or matrices across devices.

These increase communication costs and complexity. Parameter-efficient methods often avoid the need for them.

## Takeaways

- Memory = values × bytes; inference needs weights plus cache, training needs weights, gradients, optimizer states, and activations.
- Precision choices change totals by large factors; state them explicitly.
- Freezing weights and quantizing them are the biggest savings for application teams.

## Self-check questions

1. Compute the 16-bit weight memory of a 13-billion-parameter model.
2. Why can the same model need 56 GB in one setup and 112 GB in another?
3. Where does LoRA's memory saving come from?

## Hands-on tie-in with this roadmap

- [Day 142: Inference servers](../../days/day141_day147/day142.md): GPU memory math, batching, KV cache, and quantization.
- [Day 143: Benchmarking inference](../../days/day141_day147/day143.md): throughput versus latency and quantization effects.

Next: [Numerical Representations](ch07_3_3_numerical_representations.md)

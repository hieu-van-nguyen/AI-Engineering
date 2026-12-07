# 7.3 Memory Bottlenecks

[Book index](../../ai_engineering_book.md) · Previous: [Finetuning and RAG](ch07_2_3_finetuning_and_rag.md) · Next: [Backpropagation and Trainable Parameters](ch07_3_1_backpropagation_and_trainable_parameters.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

The hardest practical limit in finetuning is usually **accelerator memory**. Training a model needs far more memory than running it, because it must store extra values for learning. Understanding where the memory goes explains why techniques like LoRA and quantization exist, and lets you estimate whether a job will fit before you rent hardware.

## Where the memory goes

During training, memory holds:

1. **Model weights** (the parameters).
2. **Gradients** (one per trainable parameter).
3. **Optimizer states** (extra values per trainable parameter that the optimizer tracks).
4. **Activations** (intermediate results from the forward pass, kept for the backward pass).

Inference needs only the weights (plus a cache of keys and values for long contexts; see [Model Size](../ch02/ch02_2_2_model_size.md)). Training needs all four.

## What this section covers

| Topic | Question |
|-------|----------|
| [Backpropagation and Trainable Parameters](ch07_3_1_backpropagation_and_trainable_parameters.md) | Why does learning need extra memory, and what decides how much? |
| [Memory Math](ch07_3_2_memory_math.md) | How do you estimate memory for inference and training? |
| [Numerical Representations](ch07_3_3_numerical_representations.md) | How do number formats change memory and stability? |
| [Quantization](ch07_3_4_quantization.md) | How do you shrink the model by storing weights in fewer bits? |

## The levers that reduce memory

| Lever | Effect |
|-------|--------|
| Train **fewer parameters** (PEFT) | Cuts gradients and optimizer states |
| Use **lower-precision numbers** | Halves or quarters the bytes per value |
| **Quantize** frozen weights | Shrinks the weights themselves |
| Smaller **batches** and **gradient accumulation** | Reduces activation memory |
| **Gradient checkpointing** | Recomputes activations instead of storing them, trading time for memory |
| **Distribute** across devices | Shards weights, gradients, and states |

## Self-check questions

1. List the four things training stores that inference mostly does not.
2. Name three levers that reduce training memory.

## Hands-on tie-in with this roadmap

- [Day 142: Inference servers](../../days/day141_day147/day142.md): GPU memory math, batching, and quantization.
- [Day 56: PEFT/LoRA](../../days/day50_day56/day56.md): LoRA and QLoRA concepts.

Next: [Backpropagation and Trainable Parameters](ch07_3_1_backpropagation_and_trainable_parameters.md)

# 7.4.1 Parameter-Efficient Finetuning

[Book index](../../ai_engineering_book.md) · [Finetuning techniques](ch07_4_finetuning_techniques.md) · Previous: [Finetuning Techniques](ch07_4_finetuning_techniques.md) · Next: [Model Merging and Multi-Task Finetuning](ch07_4_2_model_merging_and_multi_task_finetuning.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand parameter-efficient finetuning (PEFT), how LoRA works, and how to use it in practice.

## The idea

Full finetuning updates every weight, which needs memory for gradients and optimizer states for all of them (see [Memory Math](ch07_3_2_memory_math.md)). **PEFT** freezes the original weights and trains only a **small number of extra or selected parameters**. The result approaches full-finetuning quality on many tasks with a fraction of the memory, a small file to store per task, and faster experiments.

## Families of PEFT methods

| Family | How it works | Notes |
|--------|--------------|-------|
| **Adapters** | Insert small trainable modules between existing layers | Early popular approach; adds a little inference latency unless merged |
| **Low-rank adaptation (LoRA)** | Learn a low-rank update to selected weight matrices | Most widely used; can be merged into the weights for no extra latency |
| **Prompt, prefix, and soft-prompt tuning** | Learn vectors prepended to the input or to internal states | Very few parameters; usually less capable on hard tasks |
| **Selective tuning (for example, bias-only)** | Train a small hand-picked subset of existing parameters | Simple; limited expressiveness |

## How LoRA works

For a weight matrix **W** of size d × k, LoRA does not change W. It learns two small matrices:

- **A** of size r × k, and
- **B** of size d × r,

where the **rank r** is small (for example 4, 8, or 16). The effective weight becomes:

```
W' = W + (alpha / r) · B · A
```

Only A and B are trained. `alpha` is a scaling constant that controls how strongly the update is applied. B is usually initialized to zero, so training starts exactly from the original model.

### Parameter count

For d = k = 4096:

| Approach | Trainable parameters in this one matrix |
|----------|------------------------------------------|
| Full update | 4096 × 4096 = 16,777,216 |
| LoRA, rank 8 | 8 × (4096 + 4096) = 65,536 (about 0.39% of full) |
| LoRA, rank 16 | 16 × (4096 + 4096) = 131,072 (about 0.78% of full) |

Applied across the chosen matrices of a whole model, this yields a very small trainable fraction.

### Why it works
The weight changes needed to adapt a pretrained model to a new task often lie in a **low-dimensional subspace**, so a low-rank update can capture most of what is needed.

## Practical LoRA choices

| Setting | What it does | Guidance |
|---------|--------------|----------|
| **Rank r** | Capacity of the update | Start small (for example 8), increase if the model underfits; test |
| **alpha** | Scales the update | Often set in proportion to the rank; tune together with the learning rate |
| **Target modules** | Which matrices get adapters | Attention projections are a common start; adding feed-forward layers increases capacity and cost |
| **Dropout** | Regularization on the adapter | Small values can help on small datasets |
| **Learning rate** | Step size | Adapters often tolerate higher rates than full finetuning; tune |
| **Base precision** | 16-bit or quantized | Quantized base (QLoRA-style) saves the most memory (see [Quantization](ch07_3_4_quantization.md)) |

## Using and serving adapters

- **Save only the adapter:** a small file (often megabytes) instead of a full copy of the model.
- **Swap adapters at runtime:** one base model can serve many tasks or customers, each with its own adapter, which is attractive for multi-tenant products.
- **Merge into the base** for deployment with no added latency, when only one adapter is needed.
- **Version adapters with their base model;** an adapter only works with the base it was trained on.

## Limits and trade-offs

- **Capacity:** on very hard tasks or large domain shifts, full finetuning can still be better.
- **Learning versus forgetting:** PEFT tends to forget less because the base weights stay intact, but it may also learn less.
- **Hyperparameter sensitivity:** rank, alpha, and learning rate interact; run small sweeps.
- **Quantization interplay:** merging an adapter into a quantized base needs care and re-evaluation.

## Tooling

Open-source libraries implement these methods (the Hugging Face `peft` library is listed in this roadmap, along with training stacks for supervised finetuning). Check current documentation for APIs, since they change.

## Takeaways

- PEFT trains a small set of parameters while freezing the base, cutting memory and storage dramatically.
- LoRA adds low-rank matrices A and B so that W' = W + (alpha/r)·B·A; rank 8 on a 4096 × 4096 matrix trains about 0.39% of its parameters.
- Adapters are small, swappable, and mergeable; evaluate on your task before assuming they match full finetuning.

## Self-check questions

1. How many trainable parameters does LoRA with rank 8 add to a 4096 × 4096 matrix?
2. Why initialize B to zero?
3. Give two benefits of keeping adapters separate from the base model.

## Hands-on tie-in with this roadmap

- [Day 56: PEFT/LoRA](../../days/day50_day56/day56.md): LoRA fine-tune of a small open model on a toy instruction set.
- [Day 146: Fine-tune run](../../days/day141_day147/day146.md): SFT with LoRA or QLoRA and run tracking.

Next: [Model Merging and Multi-Task Finetuning](ch07_4_2_model_merging_and_multi_task_finetuning.md)

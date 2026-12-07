# 7.4 Finetuning Techniques

[Book index](../../ai_engineering_book.md) · Previous: [Quantization](ch07_3_4_quantization.md) · Next: [Parameter-Efficient Finetuning](ch07_4_1_parameter_efficient_finetuning.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Given the memory limits of the previous section, practitioners developed techniques that make finetuning affordable and flexible: train only a small part of the model, combine several models into one, and apply a set of practical habits for data, hyperparameters, and evaluation.

## What this section covers

| Topic | Question |
|-------|----------|
| [Parameter-Efficient Finetuning](ch07_4_1_parameter_efficient_finetuning.md) | How can you adapt a model by training only a small number of parameters? |
| [Model Merging and Multi-Task Finetuning](ch07_4_2_model_merging_and_multi_task_finetuning.md) | How do you combine skills from several finetuned models or tasks? |
| [Finetuning Tactics](ch07_4_3_finetuning_tactics.md) | What practical choices decide success: base model, data, hyperparameters, monitoring? |

## Principle: start light, measure, escalate

```
Prompting and RAG baseline
    -> small PEFT pilot on a good dataset
    -> evaluate against baselines (target task + general behavior + safety)
    -> scale up data or method only if the evidence supports it
```

## Self-check questions

1. Why are parameter-efficient methods the usual starting point?
2. What question does model merging address?

## Hands-on tie-in with this roadmap

- [Day 56: PEFT/LoRA](../../days/day50_day56/day56.md): LoRA fine-tune of a small open model.
- [Day 146: Fine-tune run](../../days/day141_day147/day146.md): a tracked SFT run with LoRA or QLoRA.

Next: [Parameter-Efficient Finetuning](ch07_4_1_parameter_efficient_finetuning.md)

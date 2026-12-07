# 7.5 Summary

[Book index](../../ai_engineering_book.md) · Previous: [Finetuning Tactics](ch07_4_3_finetuning_tactics.md) · Next: [Chapter 8: Data Curation](../ch08/ch08_1_data_curation.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Chapter 7 in one paragraph

Finetuning adapts a model by training it further, which changes its weights. It is the heaviest adaptation technique, so first decide whether it is warranted: finetuning suits behavior, format, style, narrow skills, cost and latency reduction, and privacy needs, while RAG suits missing or changing facts. Training is limited mainly by memory: weights, gradients, optimizer states, and activations, which depend on the number of trainable parameters and on numeric precision. Parameter-efficient methods such as LoRA and quantized bases make finetuning practical; merging and multi-task training combine skills; and disciplined tactics (a good dataset, a held-out test set, careful hyperparameters, and thorough evaluation) decide success.

## Recap by section

| Section | Key ideas |
|---------|-----------|
| [Finetuning Overview](ch07_1_finetuning_overview.md) | Changes the weights; kinds of finetuning; workflow with baselines first |
| [When to Finetune](ch07_2_when_to_finetune.md) | Decision flow: measure, prompt, retrieve, then finetune |
| [Reasons to Finetune](ch07_2_1_reasons_to_finetune.md) | Task quality, format and style, cost and latency, privacy, bias correction |
| [Reasons Not to Finetune](ch07_2_2_reasons_not_to_finetune.md) | Data and ops costs, weak at adding knowledge, forgetting, maintenance |
| [Finetuning and RAG](ch07_2_3_finetuning_and_rag.md) | RAG for facts, finetuning for form; combine when needed |
| [Memory Bottlenecks](ch07_3_memory_bottlenecks.md) | Weights, gradients, optimizer states, activations; levers to reduce |
| [Backpropagation and Trainable Parameters](ch07_3_1_backpropagation_and_trainable_parameters.md) | Training loop; freezing parameters removes gradient and optimizer memory |
| [Memory Math](ch07_3_2_memory_math.md) | Bytes per parameter; 56 GB versus 112 GB examples; LoRA and QLoRA estimates |
| [Numerical Representations](ch07_3_3_numerical_representations.md) | FP32, FP16, BF16, INT8, INT4; range versus precision; mixed precision |
| [Quantization](ch07_3_4_quantization.md) | Fewer bits plus scale; PTQ versus QAT; combine with finetuning |
| [Finetuning Techniques](ch07_4_finetuning_techniques.md) | Start light, measure, escalate |
| [Parameter-Efficient Finetuning](ch07_4_1_parameter_efficient_finetuning.md) | LoRA: W' = W + (alpha/r)·B·A; small, swappable adapters |
| [Model Merging and Multi-Task Finetuning](ch07_4_2_model_merging_and_multi_task_finetuning.md) | Mixed training, forgetting, weight averaging, task arithmetic |
| [Finetuning Tactics](ch07_4_3_finetuning_tactics.md) | Base model path, data, hyperparameters, monitoring, evaluation, maintenance |

## Ideas to remember

1. Finetuning changes weights; prompting and RAG change inputs.
2. Finetune for behavior and narrow skills; use RAG for facts.
3. Measure prompt and RAG baselines before finetuning, and plan for upkeep.
4. Finetuning can cause forgetting and safety regressions; evaluate beyond the target task.
5. Training memory = weights + gradients + optimizer states + activations, and precision choices change totals a lot.
6. Freezing weights removes gradients and optimizer states; the weights themselves still occupy memory.
7. BF16 has FP32's range; mixed precision keeps 32-bit master copies for stability.
8. Quantization trades rounding error for memory and speed; always re-evaluate.
9. LoRA trains a tiny fraction of parameters and produces small, swappable adapters.
10. Keep a clean held-out test set, change one thing at a time, and track runs.

## What comes next

Chapter 8 covers dataset engineering: curating data for quality, coverage, and quantity; augmenting and synthesizing data; and processing it (inspecting, deduplicating, cleaning, and formatting). Data is the main lever behind every finetuning result in this chapter.

## Self-check questions (whole chapter)

1. For a task of your choice, argue for or against finetuning using the failure types and costs from this chapter.
2. Estimate training memory for a model size of your choice under full finetuning and LoRA, stating the precision of each item.
3. Explain how you would evaluate a finetuned model beyond its training loss.
4. Describe a system that combines RAG with a small finetuned model.

## Hands-on tie-in with this roadmap

- [Day 58: When to fine-tune](../../days/day57_day63/day58.md): the decision framework.
- [Day 56: PEFT/LoRA](../../days/day50_day56/day56.md) and [Day 146: Fine-tune run](../../days/day141_day147/day146.md): train adapters.
- [Day 147: Fine-tune evaluation](../../days/day141_day147/day147.md): the decision memo with numbers.

Next: [Chapter 8: Data Curation](../ch08/ch08_1_data_curation.md).

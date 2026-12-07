# 7.1 Finetuning Overview

[Book index](../../ai_engineering_book.md) · Previous: [Chapter 6 Summary](../ch06/ch06_4_summary.md) · Next: [When to Finetune](ch07_2_when_to_finetune.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

**Finetuning** adapts a pretrained model by **training it further** on your own data, which changes its weights. Prompting and retrieval change the *input*; finetuning changes the *model*. It is the heaviest of the common adaptation techniques: it needs data, compute, and evaluation, but it can change behavior in ways prompting cannot, and it can make a smaller model good enough for a narrow task.

Finetuning is an example of **transfer learning**: knowledge gained in one task (general language modeling during pretraining) is reused to learn another task faster and with less data than training from scratch.

## Where finetuning sits

| Technique | What changes | Cost and effort | Typical use |
|-----------|--------------|-----------------|-------------|
| Prompt engineering | The input text | Lowest | First attempt for almost everything |
| RAG ([RAG](../ch06/ch06_1_rag.md)) | The context supplied | Medium | Missing or changing knowledge |
| **Finetuning** | The model's weights | Highest | Behavior, format, style, specialized skill, cost reduction |

In the AI stack from Chapter 1, finetuning belongs to the **model development** layer ([Three Layers of the AI Stack](../ch01/ch01_7_1_three_layers_of_the_ai_stack.md)).

## Kinds of finetuning

| Kind | Training signal | Example goal |
|------|-----------------|--------------|
| **Continued (self-supervised) pretraining** | Next-token prediction on raw domain text | Familiarize the model with a domain's language, for instance legal or medical text |
| **Supervised finetuning (SFT)** | (instruction, ideal response) pairs; see [Supervised Finetuning](../ch02/ch02_3_1_supervised_finetuning.md) | Follow instructions, produce a required format, adopt a style |
| **Preference finetuning** | Comparisons of better and worse responses; see [Preference Finetuning](../ch02/ch02_3_2_preference_finetuning.md) | Align tone, helpfulness, safety with preferences |
| **Task-specific finetuning of encoders** | Labeled examples for classification or extraction | A small classifier that beats prompting at lower cost |
| **Long-context or infilling finetuning** | Specialized objectives | Extend context handling or code completion in the middle of a file |

Most application teams do **SFT**, often with parameter-efficient methods, and sometimes preference finetuning.

## Full finetuning versus parameter-efficient finetuning

- **Full finetuning** updates all the weights. It is flexible but needs a lot of memory, because training stores much more than inference does (see [Memory Bottlenecks](ch07_3_memory_bottlenecks.md)).
- **Parameter-efficient finetuning (PEFT)**, such as LoRA, updates only a small number of added or selected parameters while the original weights stay frozen. It cuts memory and storage dramatically and is the usual choice (see [Parameter-Efficient Finetuning](ch07_4_1_parameter_efficient_finetuning.md)).

## The finetuning workflow

```
1. Define the goal and a way to measure it (evaluation set, thresholds)
2. Establish baselines: prompting and RAG results to beat
3. Prepare data: collect, clean, format, split (train / validation / test)
4. Choose a base model and a method (full or PEFT)
5. Train with monitoring; save checkpoints
6. Evaluate against the baselines on held-out data
7. Deploy, monitor, and plan to retrain when the base model or data changes
```

Notice that **measurement and baselines come first**. Teams that skip this often finetune something that prompting could already do.

## What this chapter covers

| Section | Question |
|---------|----------|
| [When to Finetune](ch07_2_when_to_finetune.md) | Is finetuning the right tool, and how does it relate to RAG? |
| [Memory Bottlenecks](ch07_3_memory_bottlenecks.md) | Why is training so memory-hungry, and how do number formats and quantization help? |
| [Finetuning Techniques](ch07_4_finetuning_techniques.md) | Which methods and tactics make finetuning practical? |

Data for finetuning is covered in the dataset engineering chapter of the book.

## Self-check questions

1. What is the difference between adapting by prompting and adapting by finetuning?
2. Name three kinds of finetuning and the signal each uses.
3. Why should baselines be measured before finetuning?

## Hands-on tie-in with this roadmap

- [Day 54: Pretraining & alignment](../../days/day50_day56/day54.md): pretraining, SFT, and RLHF/DPO at a conceptual level.
- [Day 55: Fine-tune a classifier](../../days/day50_day56/day55.md): fine-tune a small encoder and compare against a zero-shot baseline.
- [Day 146: Fine-tune run](../../days/day141_day147/day146.md): a supervised finetuning run with tracked experiments.

Next: [When to Finetune](ch07_2_when_to_finetune.md)

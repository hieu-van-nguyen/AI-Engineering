# 7.4.2 Model Merging and Multi-Task Finetuning

[Book index](../../ai_engineering_book.md) · [Finetuning techniques](ch07_4_finetuning_techniques.md) · Previous: [Parameter-Efficient Finetuning](ch07_4_1_parameter_efficient_finetuning.md) · Next: [Finetuning Tactics](ch07_4_3_finetuning_tactics.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand how to give one model several abilities, either by training on several tasks or by combining separately trained models.

## The problem

You may want one model to handle several tasks (for example summarization, classification, and question answering), or to combine a domain-specialized model with a general instruction-following one. Options:

1. **Multi-task finetuning:** train on a mixture of tasks.
2. **Sequential finetuning:** train on one task, then another.
3. **Model merging:** train separate models, then combine their weights.
4. **Keep separate models or adapters** and route requests to the right one.

## Multi-task finetuning

### Simultaneous (mixed) training
Train once on a **blend of datasets** from all the tasks. This tends to work well because the model sees all tasks together and can balance them.

Design points:

- **Mixing ratios:** how much of each task. Imbalance makes the model favor large tasks, so weight deliberately and test.
- **Consistent formats:** use a uniform prompt style (with clear task instructions) so the model can tell tasks apart.
- **Evaluation per task:** report each task separately, plus general capability and safety.
- **Interference:** tasks can compete, with gains on one hurting another.

### Sequential finetuning and forgetting
Training on task A, then task B often causes **catastrophic forgetting** of A: weights move to fit B and lose what A needed. Mitigations:

- **Replay:** mix some earlier-task data into later training.
- **Lower learning rates** and **fewer steps** in later stages.
- **Parameter-efficient methods** (separate adapters per task) so earlier skills remain intact.
- **Regularization** that discourages large departures from earlier weights.

## Model merging

**Model merging** combines the weights of two or more models that came from the **same base model** into a single model, without further training on the original data. It is attractive when:

- You have several specialized models and want one that does all the jobs.
- You cannot share or access each other's training data (the data stays with each owner; only weights are combined).
- You want to avoid the cost of training on a large mixture.
- You want **on-device** or single-model deployment instead of many separate models.

### Common approaches

| Approach | Idea | Notes |
|----------|------|-------|
| **Weight averaging (model soups)** | Average the weights of several finetuned versions | Simple; works best when the models are close in weight space (same base, similar training) |
| **Task arithmetic** | Compute each model's **task vector** (finetuned weights minus base weights), then add (or subtract) scaled vectors to the base | Lets you add skills or remove behaviors by arithmetic on weights |
| **Interpolation (linear or spherical)** | Blend two models along a path between them with a mixing coefficient | Often used to trade between a general and a specialized model |
| **Conflict-aware merging** | Trim small changes and resolve sign conflicts between task vectors before combining | Reduces interference when merging many models |
| **Layer stacking** | Build a bigger model by stacking layers from different models | Experimental; usually needs further training to be reliable |
| **Merging adapters** | Combine LoRA adapters (for example, by adding scaled updates) | Convenient, since adapters are small and share the same base |

### Practical points

- Merge **models that share the same architecture and base**; otherwise the parameters do not correspond.
- **Tune merge weights** on a validation set; equal weights are a starting point, not an answer.
- **Evaluate the merged model** on every task and on general behavior and safety; some skills degrade.
- Merging is cheap to try, so it is a quick experiment before launching a larger training job.
- **Check licenses:** merging models inherits the terms of every parent.
- Merged results can be **hard to reproduce or explain**; record recipes and versions.

## Choosing an approach

| Situation | Suggested approach |
|-----------|--------------------|
| Several tasks, all data available | Multi-task mixed finetuning |
| Tasks arrive over time | Separate adapters, or replay if training sequentially |
| Specialized models from different teams, data not shared | Try merging, then evaluate |
| Strict quality per task, enough serving capacity | Separate models or adapters with routing |
| Need to add or remove one behavior | Task arithmetic or an adapter, then evaluate carefully |

## Takeaways

- Multi-task mixed training balances tasks but needs good ratios; sequential training risks forgetting.
- Merging combines weights of models from the same base without retraining, via averaging, task arithmetic, interpolation, or adapter merging.
- Always evaluate merged and multi-task models on each task, general ability, and safety.

## Self-check questions

1. Why does sequential finetuning cause forgetting, and how can you reduce it?
2. What is a task vector?
3. Give two situations where merging is more attractive than multi-task training.

## Hands-on tie-in with this roadmap

- [Day 56: PEFT/LoRA](../../days/day50_day56/day56.md): adapters are the natural unit for combining skills.
- [Day 147: Fine-tune evaluation](../../days/day141_day147/day147.md): evaluate tuned variants on a held-out set before choosing.

Next: [Finetuning Tactics](ch07_4_3_finetuning_tactics.md)

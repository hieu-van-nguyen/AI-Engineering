# 7.4.3 Finetuning Tactics

[Book index](../../ai_engineering_book.md) · [Finetuning techniques](ch07_4_finetuning_techniques.md) · Previous: [Model Merging and Multi-Task Finetuning](ch07_4_2_model_merging_and_multi_task_finetuning.md) · Next: [Summary](ch07_5_summary.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Collect the practical choices that decide whether a finetuning project succeeds: base model, method, data, hyperparameters, monitoring, and evaluation.

## 1. Choose the base model

Two common development paths:

| Path | Steps | When it fits |
|------|-------|--------------|
| **Progression (cheap to strong)** | Test the pipeline with a small, cheap model; scale up only if the target is not met | Limited budget; learning the process |
| **Distillation (strong to cheap)** | Finetune or prompt a strong model to produce high-quality data or behavior, then finetune a smaller model on that data | You need low cost or latency at scale |

Selection criteria: **quality of the base on your task before tuning**, **license and permitted use**, **size versus hardware**, **context length**, **tool and format support**, **ecosystem and tooling**, and **a strong instruction-tuned variant** if you are doing SFT (see [Model Selection Workflow](../ch04/ch04_2_1_model_selection_workflow.md)). Start from an instruction-tuned model if your task is instruction-like; start from a base model if you need maximum control and have enough data.

## 2. Choose where to finetune

- **Provider finetuning services:** easy, hosted, fewer knobs; data goes to the provider and the tuned model lives on their platform. Check terms, supported models, and portability.
- **Open-source stack on your own or rented hardware:** more control and portability, more work (see [Model Build Versus Buy](../ch04/ch04_2_2_model_build_versus_buy.md)).

## 3. Start with the data

Data quality dominates results. A few guidelines (details are in the dataset engineering chapter):

- **Quality over quantity:** accurate, consistent, well-formatted examples.
- **Match the deployment:** prompts and formats should look like production inputs, including the system prompt you will use.
- **Cover the range:** typical, hard, and edge cases, plus examples of refusals and "not found".
- **Split properly:** train, validation, and a **held-out test set** that is never used for tuning. Prevent leakage between them.
- **Start small:** a pilot with a modest dataset can reveal problems quickly; scale up after measuring the learning curve (does more data keep helping?).

## 4. Training choices

### Method
Prefer **parameter-efficient finetuning** first (see [Parameter-Efficient Finetuning](ch07_4_1_parameter_efficient_finetuning.md)); move to full finetuning only if evidence demands.

### Hyperparameters

| Hyperparameter | Notes |
|----------------|-------|
| **Learning rate** | The most important. Too high causes instability and forgetting; too low means little learning. Use a **warmup** and a **decay schedule**; tune with small experiments. |
| **Batch size** | Larger batches give smoother gradients but need more memory. Use **gradient accumulation** to simulate larger batches. |
| **Epochs / steps** | Few passes are usually enough for finetuning; more risks overfitting. Watch validation loss. |
| **Sequence length** | Must cover your examples; longer lengths use more activation memory. |
| **Loss on prompt tokens** | Decide whether the loss covers only the response tokens or also the prompt tokens. Many SFT setups train on the response only; test the effect on your task. |
| **Regularization** | Dropout, weight decay, and early stopping for small datasets. |
| **Random seed** | Fix and record it; repeat key runs with different seeds to estimate variance. |

Change **one thing at a time**, and keep a log of each run (data version, settings, results).

### Memory and speed tools
- **Mixed precision** (BF16 or FP16) with appropriate master copies.
- **Gradient checkpointing** to trade compute for memory.
- **Quantized base** with adapters for large models.
- **Efficient attention and kernels** supported by your stack.
- **Distributed training** only when needed (see [Memory Math](ch07_3_2_memory_math.md)).

## 5. Monitor training

- Track **training and validation loss** curves. Validation loss that rises while training loss falls signals **overfitting**.
- Watch for **loss spikes and NaN values**, often caused by learning rate or numerical issues.
- **Save checkpoints** regularly and keep the best by validation metrics.
- **Spot-check outputs** during training on a fixed set of prompts.
- Use an **experiment tracker** to record configurations, metrics, and artifacts.

## 6. Evaluate thoroughly

Loss alone does not tell you the model is better. Evaluate on:

1. **Your target task** with the metrics from your evaluation guideline, compared against the **prompting and RAG baselines**.
2. **General capabilities**, to detect forgetting.
3. **Safety and policy behavior.**
4. **Format and instruction compliance.**
5. **Latency and cost** at your expected load.
6. **Variance:** repeat runs and seeds.

Use the held-out test set once the settings are final (see [Step 3. Define Evaluation Methods and Data](../ch04/ch04_3_3_step_3_define_evaluation_methods_and_data.md)).

## 7. Deploy and maintain

- **Version** data, code, base model, adapter, and settings together.
- **Roll out gradually** with monitoring, and keep the previous model for rollback.
- **Monitor drift** and collect failures and feedback as the next round's training data.
- **Retrain or re-evaluate** when the base model, data, or requirements change.
- Keep a **non-finetuned baseline** running in evaluation so you can tell whether finetuning still pays off.

## 8. Common mistakes

- Finetuning before measuring prompt baselines.
- Training and testing on overlapping data.
- Using a prompt format in training that differs from production.
- Changing several settings at once.
- Judging success by training loss.
- Ignoring forgetting and safety regressions.
- Forgetting the cost of keeping the tuned model up to date.

## Takeaways

- Choose a base model by task fit, license, size, and tooling; either progress from cheap to strong or distill from strong to cheap.
- Data quality and a clean held-out set matter most; start with a small PEFT pilot.
- Tune learning rate first, monitor validation loss and outputs, and evaluate on task, general ability, safety, and cost.

## Self-check questions

1. Describe the two development paths for choosing a base model.
2. What does rising validation loss with falling training loss indicate?
3. Why should the training prompt format match production?
4. List four checks you would run before deploying a finetuned model.

## Hands-on tie-in with this roadmap

- [Day 145: Dataset curation](../../days/day141_day147/day145.md): build a quality SFT dataset with cleaning, deduplication, formats, and splits.
- [Day 146: Fine-tune run](../../days/day141_day147/day146.md): SFT with LoRA or QLoRA and tracked runs.
- [Day 147: Fine-tune evaluation](../../days/day141_day147/day147.md): tuned versus base versus prompted on a held-out set; decision memo.
- [Day 148: Distillation & small models](../../days/day148_day154/day148.md): a strong model labels data for a smaller one.

Next: [Summary](ch07_5_summary.md)

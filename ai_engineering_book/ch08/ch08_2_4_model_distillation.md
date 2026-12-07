# 8.2.4 Model Distillation

[Book index](../../ai_engineering_book.md) · [Augmentation and synthesis](ch08_2_data_augmentation_and_synthesis.md) · Previous: [AI-Powered Data Synthesis](ch08_2_3_ai_powered_data_synthesis.md) · Next: [Data Processing](ch08_3_data_processing.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand how a smaller **student** model learns from a larger **teacher** model, and when it pays off.

## The idea

**Distillation** trains a student to imitate a teacher. The student ends up cheaper and faster to run, ideally keeping much of the teacher's quality on a defined task. It is the "strong to cheap" development path from [Finetuning Tactics](../ch07/ch07_4_3_finetuning_tactics.md).

```
Teacher (large, strong, costly)  ->  produces outputs on many inputs
                                      |
Student (small, cheap)           <-  trained to reproduce them
```

## Forms of distillation

| Form | What the student learns from | Notes |
|------|------------------------------|-------|
| **Output (sequence-level) distillation** | The teacher's generated text, used as ordinary finetuning data | Simplest; works with any teacher you can call, including closed models (subject to terms) |
| **Logit (soft-label) distillation** | The teacher's full probability distribution over tokens | Richer signal; needs access to the teacher's internals or logits, so usually same-team or open models |
| **Reasoning distillation** | The teacher's step-by-step solutions | Teaches the student to reason in steps; filter for correct final answers |
| **Preference distillation** | The teacher's rankings or judgments | Trains reward or preference models, or directly aligns the student |
| **Self-distillation** | The same model's best outputs (for example, after filtering or with longer reasoning) | Improves cost or consistency without a larger teacher |

## A practical recipe

1. **Define the task and the evaluation** first, with a human-checked test set.
2. **Collect inputs** that resemble production (real or synthetic; see [AI-Powered Data Synthesis](ch08_2_3_ai_powered_data_synthesis.md)).
3. **Run the teacher** on them, with good prompts, and optionally several samples per input.
4. **Verify and filter** outputs (rules, execution, a judge, human spot checks).
5. **Finetune the student**, usually with a parameter-efficient method first ([Parameter-Efficient Finetuning](../ch07/ch07_4_1_parameter_efficient_finetuning.md)).
6. **Evaluate student versus teacher** on the held-out set, plus cost and latency.
7. **Iterate**: find where the student fails, add targeted data, and repeat.

## Why teams do it

- **Lower cost per request** and **lower latency**.
- **Smaller deployment**: run on modest hardware, in private environments, or on devices.
- **Stable behavior**: a model you control and version.
- **Shorter prompts**, since the behavior lives in the weights.

A distilled student is typically a good fit for a **narrow, stable, high-volume task**.

## Limits and risks

| Risk | Detail |
|------|--------|
| **Ceiling** | The student rarely exceeds the teacher on the distilled task, and can fall short on hard or out-of-distribution inputs |
| **Narrow transfer** | Gains are on the training distribution; general ability can drop |
| **Inherited errors and bias** | The student copies the teacher's mistakes, including confident wrong answers |
| **Style over substance** | Students can imitate tone without matching correctness; evaluate correctness |
| **Terms of use** | Provider terms may restrict using outputs to train competing or other models; check before starting |
| **Data sensitivity** | Do not send confidential or personal inputs to external teacher APIs; follow company policy and the approved gateway |
| **Evaluation leakage** | If the teacher also judges, scores can be biased in its favor ([Limitations of AI as a Judge](../ch03/ch03_4_3_limitations_of_ai_as_a_judge.md)) |
| **Maintenance** | When the teacher or the task changes, the student needs re-distillation |

## Distillation versus other options

| Option | When it fits |
|--------|--------------|
| **Prompting the strong model** | Low volume or changing tasks; fastest to start |
| **Distill to a small model** | High volume, stable task, cost or latency targets |
| **Quantize the big model** ([Quantization](../ch07/ch07_3_4_quantization.md)) | You want the same model, cheaper to serve |
| **Finetune a small model on human data** | You have enough good human-labeled data |

A practical test: if the distilled student meets the quality bar on your held-out set at a fraction of the serving cost, it is worth maintaining; if not, stay with the larger model or improve the data.

## Takeaways

- Distillation trains a small student on a strong teacher's outputs (or probabilities) to cut cost and latency on a defined task.
- Verify and filter teacher outputs, evaluate student against teacher on a human-checked set, and check licenses and data policy.
- It suits narrow, stable, high-volume tasks, and needs maintenance when the task or teacher changes.

## Self-check questions

1. What is the difference between output distillation and logit distillation?
2. Why can a student sound like the teacher yet be less correct?
3. When would prompting the strong model be a better choice than distilling?

## Hands-on tie-in with this roadmap

- [Day 148: Distillation & small models](../../days/day148_day154/day148.md): a mini distillation experiment with a cost and latency comparison.
- [Day 146: Fine-tune run](../../days/day141_day147/day146.md) and [Day 147: Fine-tune evaluation](../../days/day141_day147/day147.md): train and evaluate the student.

Next: [Data Processing](ch08_3_data_processing.md)

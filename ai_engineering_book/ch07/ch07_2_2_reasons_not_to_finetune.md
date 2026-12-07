# 7.2.2 Reasons Not to Finetune

[Book index](../../ai_engineering_book.md) · [When to finetune](ch07_2_when_to_finetune.md) · Previous: [Reasons to Finetune](ch07_2_1_reasons_to_finetune.md) · Next: [Finetuning and RAG](ch07_2_3_finetuning_and_rag.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand the costs, risks, and traps of finetuning, so you choose it deliberately.

## 1. It costs a lot beyond compute

| Cost | Detail |
|------|--------|
| **Data** | You need many high-quality, consistent examples. Collecting, cleaning, and labeling them is usually the largest effort. |
| **Expertise** | Training, debugging, and evaluating models needs ML skills that application teams may lack. |
| **Compute** | Training runs, repeated experiments, and hyperparameter search. |
| **Evaluation** | You must prove that the tuned model is better and safe. |
| **Serving** | Hosting your own model (or a provider's custom model) adds infrastructure and operations. |
| **Time** | Weeks of iteration instead of the minutes it takes to change a prompt. |

Compare these costs with what a better prompt, retrieval, or a larger model would cost.

## 2. Prompting and RAG may already be enough

Many problems blamed on the model are actually **unclear instructions, missing context, or poor examples**. These are cheap to fix. Teams that jump straight to finetuning often discover that a better prompt or retrieval would have solved the issue. Always exhaust cheaper options first, and measure.

## 3. It does not reliably add knowledge

Finetuning is good at changing *how* a model behaves, but poor as a way to **teach it new facts**:

- Facts learned this way can be **incomplete, distorted, or mixed with hallucination**.
- Updating a fact means **retraining**.
- You cannot easily show **sources** for a fact stored in weights.

For knowledge that is private, large, or changing, retrieval is usually better (see [Finetuning and RAG](ch07_2_3_finetuning_and_rag.md)).

## 4. It can hurt general ability

Training on a narrow dataset can make the model **worse at other things**, a problem called **catastrophic forgetting**. A model tuned to produce one format may lose instruction-following, safety behaviors, or reasoning on tasks outside the training distribution.

- Evaluate **both** your target task and a **broad set of general behaviors** (including safety) before and after.
- Mix in general data, use lower learning rates, or use parameter-efficient methods that leave the base weights intact.

## 5. It creates a maintenance burden

- **Base models improve quickly.** A newer general model may beat your tuned one without any tuning, making your investment obsolete.
- **Your data changes:** policies, products, and language drift, and the tuned model becomes stale.
- **Every base-model change** may require re-tuning and re-evaluation.
- You own **versioning, rollback, monitoring, and retraining pipelines**.

Plan for ongoing cost, not a one-time project.

## 6. Risks with data and safety

- **Training data can leak:** tuned models may reproduce examples (see [Information Extraction](../ch05/ch05_3_3_information_extraction.md)). Do not train on data you cannot afford to expose.
- **Safety alignment can degrade** when tuning on data that lacks safety examples.
- **Bias in your data** becomes bias in the model.
- **Legal and policy constraints:** check permission to use the data and terms for provider finetuning services and for training on model outputs.

## 7. It can lock you in

Custom provider-hosted models or specialized weights tie you to a platform or a base model. Keep prompts, data, and evaluation portable so you can switch.

## 8. Opportunity cost

Time spent on finetuning is time not spent on improving retrieval, evaluation, product design, or user feedback loops, which often deliver more value for application teams.

## Checklist: reasons to hold off

- [ ] I have not yet measured clear prompt baselines on a good evaluation set.
- [ ] The failures are about **missing or changing information**.
- [ ] I do not have enough high-quality data, or cannot get it.
- [ ] I cannot evaluate general capability and safety after tuning.
- [ ] The task or data will change soon.
- [ ] Nobody will own training, serving, and retraining.
- [ ] A stronger or newer general model might solve it without tuning.

If several boxes are ticked, improve prompts and retrieval first.

## Takeaways

- Finetuning costs data, expertise, compute, evaluation, serving, and upkeep.
- It is a weak way to add knowledge, can cause forgetting, and ties you to maintenance.
- Exhaust prompting and retrieval first, and plan for ownership if you proceed.

## Self-check questions

1. Give four costs of finetuning besides GPU time.
2. What is catastrophic forgetting and how can you detect it?
3. Why can a new base model make your finetuned model obsolete?

## Hands-on tie-in with this roadmap

- [Day 58: When to fine-tune](../../days/day57_day63/day58.md): include maintenance and cost in the decision framework.
- [Day 144: Build vs buy](../../days/day141_day147/day144.md): API versus self-hosted cost, privacy, latency, and ops burden.

Next: [Finetuning and RAG](ch07_2_3_finetuning_and_rag.md)

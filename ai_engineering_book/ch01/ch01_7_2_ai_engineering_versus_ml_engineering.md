# 1.4.2 AI Engineering Versus ML Engineering

[Book index](../../ai_engineering_book.md) · [Stack overview](ch01_7_the_ai_engineering_stack.md) · Previous: [Three Layers of the AI Stack](ch01_7_1_three_layers_of_the_ai_stack.md) · Next: [AI Engineering Versus Full-Stack Engineering](ch01_7_3_ai_engineering_versus_full_stack_engineering.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

A short comparison table is already in [From Foundation Models to AI Engineering](ch01_4_from_foundation_models_to_ai_engineering.md). This note goes deeper into how the layers and workflow differ.

## Same layers, different emphasis

Both disciplines use the three layers from the [previous note](ch01_7_1_three_layers_of_the_ai_stack.md). The difference is where the work concentrates.

| Layer | Classic ML engineering | AI engineering |
|-------|------------------------|----------------|
| Infrastructure | Needed, often for training and serving your own models | Needed, but frequently consumed from a provider |
| Model development | **Central.** Feature work, training, tuning, and dataset building | **Lighter.** Selecting, adapting, and sometimes finetuning an existing model |
| Application development | Smaller part: wrap the model in a service | **Central.** Prompts, context, evaluation, and interface |

## How the workflow differs

**Classic ML (bottom-up, model-first):**

```
Collect labeled data -> Train model -> Evaluate -> Deploy -> Build product around it
```

You need data and a trained model before users see anything.

**AI engineering (top-down, product-first):**

```
Build product with a hosted model -> Evaluate -> Gather real usage -> Invest in data/finetuning if needed
```

Users and feedback arrive earlier, and the data you collect can later justify finetuning.

## What shifts in practice

- **Evaluation moves up in importance.** Open-ended outputs and strong models make "is this good?" a hard, central question. Evaluation is a first-class activity, not a final step.
- **Prompt and context work replaces much of feature engineering.** The levers are instructions, examples, retrieved documents, and tool definitions.
- **Data needs change.** You still need data, but often for evaluation and for retrieval corpora first; training data comes later, if at all.
- **Cost and latency are dominant constraints.** Large models make each request expensive and slow, so optimization is part of ordinary application design.
- **Less control over the model.** When the model belongs to a provider, you cannot inspect or fix it; you manage risk through evaluation, fallbacks, and guardrails.
- **Faster iteration cycles.** Changing a prompt takes minutes; retraining takes much longer.

## What carries over from ML engineering

- Treating data quality as critical.
- Running experiments and comparing against baselines.
- Monitoring in production and watching for drift.
- Care with evaluation design and avoiding leakage.

An ML background helps when you reach finetuning, dataset engineering, or inference optimization, but it is not required to start building.

## Team implications

- Application-focused AI teams need strong software engineers plus evaluation-minded people.
- ML specialists add value on adaptation, optimization, and judging model quality.
- Product sense and domain expertise matter more because the barrier to a working prototype is low.

## Takeaways

- Same stack, different center of gravity: ML engineering centers on the model layer; AI engineering centers on the application layer.
- Product-first workflow and evaluation-first thinking are the hallmark changes.

## Self-check questions

1. Draw the classic ML workflow and the AI engineering workflow side by side.
2. Why does evaluation move up in importance for foundation-model applications?
3. Which ML skills remain useful for an AI engineer, and when?

## Hands-on tie-in with this roadmap

- [Day 55: Fine-tune a classifier](../../days/day50_day56/day55.md): a small bridge to the classic ML workflow.
- [Day 25: Eval harness v1](../../days/day22_day28/day25.md): evaluation as a first-class activity.

Next: [AI Engineering Versus Full-Stack Engineering](ch01_7_3_ai_engineering_versus_full_stack_engineering.md)

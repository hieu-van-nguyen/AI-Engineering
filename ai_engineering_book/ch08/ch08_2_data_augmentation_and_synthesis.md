# 8.2 Data Augmentation and Synthesis

[Book index](../../ai_engineering_book.md) · Previous: [Data Acquisition and Annotation](ch08_1_4_data_acquisition_and_annotation.md) · Next: [Why Data Synthesis](ch08_2_1_why_data_synthesis.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Real data is expensive, limited, and sometimes unavailable. **Data augmentation** creates new examples by transforming existing ones; **data synthesis** generates new examples from scratch, from rules, simulations, or other models. Both aim to improve **quantity, coverage, and quality**, but they bring their own risks: errors, lack of diversity, and a dependence on the model that generates the data.

## Augmentation versus synthesis

| | Augmentation | Synthesis |
|--|--------------|-----------|
| Starting point | Real examples | Rules, templates, simulations, or a generator model |
| Operation | Transform or perturb | Generate |
| Typical use | More variety around known cases | New cases, new tasks, new labels |
| Main risk | Label changes unintentionally | Unrealistic or low-diversity data |

The line is blurry: an AI model that paraphrases real examples is doing both.

## Where it fits

```
Real data (limited)
   -> augment and synthesize (more, broader)
   -> verify and filter (quality gate)
   -> deduplicate and format
   -> train and evaluate on real held-out data
```

The last step matters most: **always evaluate on real data**, since synthetic test data can flatter a model trained on similar synthetic data.

## What this section covers

| Topic | Question |
|-------|----------|
| [Why Data Synthesis](ch08_2_1_why_data_synthesis.md) | What does synthetic data buy you, and where does it fall short? |
| [Traditional Data Synthesis Techniques](ch08_2_2_traditional_data_synthesis_techniques.md) | What can rules, templates, perturbation, and simulation do? |
| [AI-Powered Data Synthesis](ch08_2_3_ai_powered_data_synthesis.md) | How do you use models to generate and verify data? |
| [Model Distillation](ch08_2_4_model_distillation.md) | How do you transfer a strong model's ability to a smaller one? |

## Self-check questions

1. Define augmentation and synthesis, and give an example that is both.
2. Why must the final evaluation use real data?

## Hands-on tie-in with this roadmap

- [Day 76: Retrieval eval set](../../days/day71_day77/day76.md): synthetic question generation followed by human checking.
- [Day 148: Distillation & small models](../../days/day148_day154/day148.md): a strong model labels data for a smaller one.

Next: [Why Data Synthesis](ch08_2_1_why_data_synthesis.md)

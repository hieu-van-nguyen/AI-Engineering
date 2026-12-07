# 8.1 Data Curation

[Book index](../../ai_engineering_book.md) · Previous: [Chapter 7 Summary](../ch07/ch07_5_summary.md) · Next: [Data Quality](ch08_1_1_data_quality.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

A model learns from the data it sees, so **what you put in the dataset decides what you get out**. Curation is the work of deciding what data a model should learn from: how good it is, what it covers, how much of it there is, and where it comes from. Better data often beats a bigger model or a cleverer algorithm, and it is the lever application teams control most.

The earlier chapters already depend on this: [Training Data](../ch02/ch02_1_training_data.md) explains where foundation-model data comes from, [Finetuning Tactics](../ch07/ch07_4_3_finetuning_tactics.md) says data quality dominates results, and evaluation sets ([Step 3. Define Evaluation Methods and Data](../ch04/ch04_3_3_step_3_define_evaluation_methods_and_data.md)) are datasets too.

## Model-centric versus data-centric work

| Approach | Focus | Typical moves |
|----------|-------|---------------|
| Model-centric | Improve the algorithm or architecture on a fixed dataset | Bigger model, new loss, tuning |
| **Data-centric** | Improve the dataset for a fixed model | Fix labels, add missing cases, remove noise, rebalance |

For application teams working with existing foundation models, the data-centric path is usually where the gains are.

## Start from the goal

What "good data" means depends on what the model must do. Before collecting anything, write down:

1. **The behavior** you want (follow a format, answer from context, use a tool, adopt a tone).
2. **The training stage** (continued pretraining, instruction finetuning, preference finetuning; see [Post-Training](../ch02/ch02_3_post_training.md)). Each wants a different data shape.
3. **The evaluation** that will tell you the data worked.

| Training stage | Data shape | Main concern |
|----------------|------------|--------------|
| Continued pretraining | Large amounts of raw text | Breadth, quality, deduplication |
| Instruction finetuning (SFT) | (instruction, response) pairs | Correctness, consistency, diversity of instructions |
| Preference finetuning | (prompt, better response, worse response) | Reliable comparisons |
| Evaluation | Inputs plus expected outputs or criteria | Representativeness, no leakage |

## The four curation questions

| Question | Section |
|----------|---------|
| Is each example **good**? | [Data Quality](ch08_1_1_data_quality.md) |
| Does the set **cover** the situations the model will meet? | [Data Coverage](ch08_1_2_data_coverage.md) |
| Is there **enough** of it? | [Data Quantity](ch08_1_3_data_quantity.md) |
| **Where does it come from**, and how is it labeled? | [Data Acquisition and Annotation](ch08_1_4_data_acquisition_and_annotation.md) |

## Quality, coverage, quantity: how they trade off

A small, clean, well-covered dataset often beats a large noisy one. When you have a budget, spend it roughly in this order:

1. Remove or fix bad examples (quality).
2. Fill in missing situations (coverage).
3. Add more of what already works (quantity), checking whether returns are diminishing.

## Self-check questions

1. Why is data-centric work usually the better lever for application teams?
2. How do the data needs of SFT, preference finetuning, and evaluation differ?
3. In what order would you spend a limited data budget, and why?

## Hands-on tie-in with this roadmap

- [Day 145: Dataset curation](../../days/day141_day147/day145.md): build a quality SFT dataset with cleaning, deduplication, formats, and splits.
- [Day 24: Dataset for evals](../../days/day22_day28/day24.md): hand-label a small evaluation set.

Next: [Data Quality](ch08_1_1_data_quality.md)

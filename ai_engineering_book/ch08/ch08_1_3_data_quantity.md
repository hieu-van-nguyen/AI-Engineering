# 8.1.3 Data Quantity

[Book index](../../ai_engineering_book.md) · [Data curation](ch08_1_data_curation.md) · Previous: [Data Coverage](ch08_1_2_data_coverage.md) · Next: [Data Acquisition and Annotation](ch08_1_4_data_acquisition_and_annotation.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Decide how much data you need, and learn to find out empirically instead of guessing.

## There is no universal number

"How many examples do I need?" depends on:

| Factor | Effect on how much data you need |
|--------|----------------------------------|
| **Finetuning method** | Parameter-efficient methods can work with less data than full finetuning ([Parameter-Efficient Finetuning](../ch07/ch07_4_1_parameter_efficient_finetuning.md)) |
| **Task complexity** | Simple formatting or classification needs fewer examples than open-ended reasoning |
| **Base model strength** | A strong base model needs fewer examples to learn a behavior |
| **Data quality** | Clean, consistent data needs fewer examples |
| **Required accuracy** | Higher targets need more data and more careful coverage |
| **Diversity of inputs** | Wider input range needs more examples |

Treat any figure quoted from a paper or a blog as one data point for someone else's task, not as a rule.

## Find out with a learning curve

1. Start with a **small, high-quality pilot** (for example, a few hundred examples).
2. Train on **increasing fractions** of it, such as 25%, 50%, 100%.
3. **Evaluate each model** on the same held-out set.
4. Plot score against data size.

| Curve shape | Meaning | Action |
|-------------|---------|--------|
| Steep and still rising | More data will help | Collect more |
| Flattening | Diminishing returns | Improve quality, coverage, or method instead |
| Flat from the start | Data is not the bottleneck, or the data is bad | Check labels, task definition, base model |
| Noisy | Eval set too small or training unstable | Enlarge the eval set; repeat with seeds |

## Splitting the data

Keep **train, validation, and test** sets separate, and prevent leakage between them (including near-duplicates; see [Deduplicate Data](ch08_3_2_deduplicate_data.md)).

Example: 1,000 examples split 80/10/10 gives 800 train, 100 validation, 100 test.

### How big must the test set be?

A score on a small test set is noisy. For an accuracy near 0.8, the standard error is about sqrt(p(1 − p) / n), and a rough 95% interval is ±1.96 standard errors (illustrative arithmetic):

| Test examples (n) | Standard error | Rough 95% interval |
|-------------------|----------------|--------------------|
| 100 | 0.040 | about ±7.8 points |
| 400 | 0.020 | about ±3.9 points |
| 1,000 | 0.0126 | about ±2.5 points |

With 100 test examples, a gain of 3 points is inside the noise. Size the test set to the **smallest difference you need to detect**, and compare models on the same examples.

## Quality, quantity, and cost

- **Annotation and review cost scales with count**, while quality problems scale too, so cheap bulk data can be a false economy.
- **Synthetic data** can raise quantity cheaply but needs filtering ([AI-Powered Data Synthesis](ch08_2_3_ai_powered_data_synthesis.md)).
- **Token budget:** training cost scales with total tokens, so examples times average length matters (for example, 1,000 examples at 350 tokens each is 350,000 tokens per epoch).

## Pretraining versus finetuning scale

Finetuning datasets are tiny next to pretraining corpora. Behavior and format can often be taught with a modest, clean set, while **teaching broad new knowledge** needs much more data and is better handled by retrieval ([Finetuning and RAG](../ch07/ch07_2_3_finetuning_and_rag.md)).

## Takeaways

- No fixed number of examples is "enough"; run a small pilot and plot a learning curve.
- Size the test set to the difference you need to detect; small sets give noisy scores.
- When the curve flattens, improve quality, coverage, or method instead of adding more of the same.

## Self-check questions

1. What does a flat learning curve from the first point suggest?
2. Why is a 3-point gain on 100 test examples unreliable?
3. List four factors that change how much data you need.

## Hands-on tie-in with this roadmap

- [Day 145: Dataset curation](../../days/day141_day147/day145.md): target a 500 to 2,000 example dataset with proper splits.
- [Day 147: Fine-tune evaluation](../../days/day141_day147/day147.md): compare models on a held-out set.

Next: [Data Acquisition and Annotation](ch08_1_4_data_acquisition_and_annotation.md)

# 8.4 Summary

[Book index](../../ai_engineering_book.md) · Previous: [Format Data](ch08_3_4_format_data.md) · Next: [Chapter 9: Understanding Inference Optimization](../ch09/ch09_1_understanding_inference_optimization.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Chapter 8 in one paragraph

A model is only as good as the data it learns from, so dataset engineering is a core skill. Curate data for **quality** (relevant, consistent, correct, compliant), **coverage** (spanning real usage plus rare and hard cases), and **quantity** (found with a learning curve, not a guess), sourcing it from products, experts, public, licensed, or synthetic origins with clear rights and good annotation guidelines. Augment and synthesize data with rules, perturbation, simulation, models, and distillation, verifying everything and evaluating on real data. Finally, process it: inspect, deduplicate, clean and filter, and format to match the model's template, keeping the pipeline scripted, logged, and versioned.

## Recap by section

| Section | Key ideas |
|---------|-----------|
| [Data Curation](ch08_1_data_curation.md) | Data-centric work; different stages need different data shapes |
| [Data Quality](ch08_1_1_data_quality.md) | Relevant, aligned, consistent, correct, formatted, unique, compliant, complete; kappa example |
| [Data Coverage](ch08_1_2_data_coverage.md) | Diversity dimensions; find gaps; over-represent rare or hard cases |
| [Data Quantity](ch08_1_3_data_quantity.md) | Learning curves; splits; test-set size and noise |
| [Data Acquisition and Annotation](ch08_1_4_data_acquisition_and_annotation.md) | Sources, rights and privacy, guidelines, agreement checks, provenance |
| [Data Augmentation and Synthesis](ch08_2_data_augmentation_and_synthesis.md) | Augment versus synthesize; evaluate on real data |
| [Why Data Synthesis](ch08_2_1_why_data_synthesis.md) | Quantity, coverage, privacy, cost; limits and model collapse |
| [Traditional Data Synthesis Techniques](ch08_2_2_traditional_data_synthesis_techniques.md) | Templates, perturbation, simulation, programmatic verification |
| [AI-Powered Data Synthesis](ch08_2_3_ai_powered_data_synthesis.md) | Generation pipeline, diversity controls, verification, audit |
| [Model Distillation](ch08_2_4_model_distillation.md) | Teacher and student; recipe; limits and terms of use |
| [Data Processing](ch08_3_data_processing.md) | Scripted, logged, versioned pipeline |
| [Inspect Data](ch08_3_1_inspect_data.md) | Read samples; statistics; slices; hunt specific problems |
| [Deduplicate Data](ch08_3_2_deduplicate_data.md) | Exact, near (Jaccard, MinHash), semantic; train-test leakage |
| [Clean and Filter Data](ch08_3_3_clean_and_filter_data.md) | Repair versus remove; sensitive data; thresholds by reading |
| [Format Data](ch08_3_4_format_data.md) | Record shapes, chat template, loss mask, truncation, validation |

## Ideas to remember

1. Better data is usually a bigger lever than a bigger model for application teams.
2. Quality first: read samples, measure agreement, fix before adding more.
3. Coverage means spanning real usage; over-represent rare and hard cases, keep evaluation close to reality.
4. Use a learning curve to decide quantity, and size the test set to the difference you need to detect.
5. Check license, privacy, and company policy for every source, including other models' outputs.
6. Synthetic data needs verification, diversity controls, human audit, and real evaluation data.
7. Distillation moves a strong model's behavior into a cheaper one for narrow, stable, high-volume tasks.
8. Deduplicate within training data and, above all, between training and evaluation data.
9. Log what every cleaning and filtering step removes, and re-check coverage afterward.
10. Match training format and chat template to production, and validate before training.

## What comes next

Chapter 9 covers inference optimization: where model serving time and cost go, performance metrics, hardware, and techniques to make models and whole services faster and cheaper. It builds on the memory and quantization ideas from Chapter 7.

## Self-check questions (whole chapter)

1. Design a dataset plan for a task of your choice: sources, quality checks, coverage dimensions, and size, with a learning-curve experiment.
2. Describe a synthetic data pipeline with at least three verification steps and a human audit.
3. Explain how train and test leakage can arise and how to prevent it.
4. List the checks you would run on a formatted SFT file before launching a training job.

## Hands-on tie-in with this roadmap

- [Day 145: Dataset curation](../../days/day141_day147/day145.md): build the cleaned, deduplicated, formatted, split dataset.
- [Day 148: Distillation & small models](../../days/day148_day154/day148.md): a mini distillation experiment.
- [Day 137: Data protection](../../days/day134_day140/day137.md): redaction for sensitive data.

Next: [Chapter 9: Understanding Inference Optimization](../ch09/ch09_1_understanding_inference_optimization.md).

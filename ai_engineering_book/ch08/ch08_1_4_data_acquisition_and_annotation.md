# 8.1.4 Data Acquisition and Annotation

[Book index](../../ai_engineering_book.md) · [Data curation](ch08_1_data_curation.md) · Previous: [Data Quantity](ch08_1_3_data_quantity.md) · Next: [Data Augmentation and Synthesis](ch08_2_data_augmentation_and_synthesis.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Know where data can come from, what rights and risks come with each source, and how to get reliable labels.

## Sources of data

| Source | Strengths | Risks |
|--------|-----------|-------|
| **Your own product data** (logs, tickets, chats, documents, user feedback) | Matches real usage; often the best data; improves over time (a data flywheel) | Privacy, consent, sensitive content, bias toward current users |
| **Domain experts** writing or reviewing examples | High quality, covers hard cases | Slow and costly |
| **Public datasets** | Free, standardized | May not match your task; license limits; may overlap with benchmarks or with the model's pretraining data |
| **Purchased or licensed data** | Defined rights, sometimes curated | Cost; check terms for model training |
| **Web or scraped data** | Large and diverse | Legal, copyright, quality, and safety issues; needs heavy cleaning |
| **Synthetic data** | Cheap, scalable, controllable | Quality and diversity limits ([Synthesis](ch08_2_data_augmentation_and_synthesis.md)) |

### The data flywheel

Ship a product, collect usage and feedback (with permission), turn good and bad outcomes into training and evaluation data, improve the model, and attract more usage. Teams with this loop compound their advantage, which is one reason to design logging and feedback capture early ([Day 128: Tracing & logging](../../days/day127_day133/day128.md)).

## Rights, privacy, and compliance

Before using any data, check:

- **License and terms of use**: does it allow model training and commercial use? This applies to datasets and to outputs of other models (provider terms often limit training on their outputs).
- **Personal and sensitive data**: remove or avoid it; models can memorize and leak training text ([Information Extraction](../ch05/ch05_3_3_information_extraction.md)).
- **Consent and purpose**: was the data collected for a use compatible with this one?
- **Data residency and retention** rules.
- **Company policy**: use the approved gateway and approved tools; do not send confidential data to external APIs.

When unsure, ask legal or privacy teams before building on the data. Rights problems are far cheaper to avoid than to unwind after training.

## Annotation: producing labels and responses

Annotation can mean assigning a label, writing an ideal response, ranking responses, or marking spans. Options:

| Approach | Good for | Watch for |
|----------|----------|-----------|
| **Domain experts** | Specialized, high-stakes tasks | Cost, availability |
| **Trained crowd or vendor workforce** | Volume with clear guidelines | Guideline drift, uneven quality |
| **Users** (thumbs, edits, accepted suggestions) | Free signals at scale | Noisy and biased; implicit feedback is not always a preference |
| **Models as annotators** | Cheap first pass | Model errors and bias; validate against humans ([AI as a Judge](../ch03/ch03_4_ai_as_a_judge.md)) |
| **Hybrid**: model proposes, humans review | Best cost and quality balance for many tasks | Reviewers rubber-stamping model output |

## Writing good annotation guidelines

Guidelines are the main quality lever for human labeling:

1. **Define each label** with a plain-language rule.
2. Give **positive and negative examples**, including borderline cases and how to decide them.
3. State **what to do when unsure** (skip, flag, choose a default).
4. Keep a **change log** and update the guidelines as disagreements reveal gaps.
5. **Pilot first**: have several people label the same 50 items, compare, and revise the guidelines before scaling.

## Quality control during annotation

- **Overlap**: have a portion labeled by several people and measure agreement (see the kappa example in [Data Quality](ch08_1_1_data_quality.md)).
- **Gold items**: seed known-answer items to catch careless work.
- **Spot checks** and feedback to annotators.
- **Track per-annotator stats** to find systematic differences.
- **Resolve disagreements** by discussion or adjudication, then fold the lessons into the guidelines.

## Practical advice

- **Start small and iterate**: label a few hundred items, train, inspect errors, refine guidelines, then scale.
- **Keep a human-labeled core** for evaluation even if training data is model-generated.
- **Record provenance**: source, collection date, annotator or model, guideline version, and license for each item. You will need it for debugging and audits.
- **Treat annotator wellbeing seriously** when content may be disturbing.

## Takeaways

- Sources range from your own product data (often best) to public, licensed, scraped, and synthetic data, each with rights and quality trade-offs.
- Check licenses, privacy, and policy before using any data, including other models' outputs.
- Clear guidelines, overlap and agreement checks, and recorded provenance make annotation reliable.

## Self-check questions

1. What is a data flywheel and what must you set up early to get one?
2. List three checks before training on a dataset you did not create.
3. How would you pilot an annotation guideline before scaling?

## Hands-on tie-in with this roadmap

- [Day 24: Dataset for evals](../../days/day22_day28/day24.md): hand-label a small set.
- [Day 137: Data protection](../../days/day134_day140/day137.md): PII detection and redaction before data is used.
- [Day 145: Dataset curation](../../days/day141_day147/day145.md): assemble and review a dataset.

Next: [Data Augmentation and Synthesis](ch08_2_data_augmentation_and_synthesis.md)

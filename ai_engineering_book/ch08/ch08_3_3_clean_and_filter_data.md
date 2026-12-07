# 8.3.3 Clean and Filter Data

[Book index](../../ai_engineering_book.md) · [Data processing](ch08_3_data_processing.md) · Previous: [Deduplicate Data](ch08_3_2_deduplicate_data.md) · Next: [Format Data](ch08_3_4_format_data.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Remove or repair noise, sensitive content, and low-quality or off-task items, without throwing away useful data.

## Cleaning versus filtering

- **Cleaning** modifies an item to fix a problem (strip markup, repair encoding, redact personal data).
- **Filtering** removes whole items that fail a test (too short, wrong language, low quality, unsafe).

Prefer cleaning when the item is otherwise valuable; filter when repair is not reliable.

## Common cleaning steps

| Step | Detail |
|------|--------|
| **Fix encoding and Unicode** | Normalize to one form; remove control characters and mojibake |
| **Strip boilerplate and markup** | HTML, navigation text, headers, footers, signatures, cookie notices |
| **Normalize whitespace and punctuation** | Collapse repeated spaces and blank lines |
| **Repair truncation or formatting** | Fix broken JSON, unbalanced code blocks, cut-off lists, or drop if unfixable |
| **Remove or mask sensitive data** | Names, emails, phone numbers, addresses, IDs, credentials |
| **Remove model-generated tells** | Stock phrases and disclaimers that you do not want the student to learn |
| **Standardize labels** | Merge synonyms of the same label; fix case and spelling |
| **Standardize units and formats** | Dates, currencies, number formats |

Cleaning can **change the meaning**. Check a sample after each step, and keep the original alongside the cleaned version.

## Sensitive and private data

- **Detect** with pattern rules (structured identifiers), dictionaries, and named-entity models, then **review** a sample, because detectors miss and over-flag.
- **Redact or replace** with consistent placeholders (the same person gets the same placeholder within a document, so the text still makes sense).
- **Remove entire records** when redaction cannot make them safe.
- **Secrets** such as keys and passwords found in text must be removed, and the exposure reported through your normal channels.
- Treat the **detector itself** as sensitive: keep its logs free of the raw data.

Redaction reduces risk but is not a guarantee; combine it with access control and retention limits ([Day 137: Data protection](../../days/day134_day140/day137.md)).

## Common filters

| Filter | Removes |
|--------|---------|
| **Length** | Too short to be informative, too long to fit the context window |
| **Language** | Items outside the target languages |
| **Format validity** | Records that fail parsing or schema checks |
| **Rule-based quality** | Excess symbols, repetitive text, low ratio of real words, boilerplate-heavy pages |
| **Heuristic quality for web text** | Very short lines, lists of links, repeated lines, mostly uppercase |
| **Safety and policy** | Toxic, harmful, or disallowed content, per your policy |
| **Relevance** | Off-topic items for your task |
| **Conflict and consistency** | Same input with contradictory labels; response that violates the instruction |
| **Model-based quality score** | A classifier or judge scores each item against a rubric; drop the lowest scoring |
| **Verification** | For synthetic data: failed unit tests, wrong answers, unsupported claims ([AI-Powered Data Synthesis](ch08_2_3_ai_powered_data_synthesis.md)) |
| **Contamination** | Items that overlap with evaluation data or benchmarks ([Deduplicate Data](ch08_3_2_deduplicate_data.md)) |

## Choosing thresholds

1. Compute the score or feature for every item.
2. **Read items on both sides of candidate thresholds**, especially near the cut.
3. Pick the threshold that removes mostly bad items without discarding too many good ones.
4. **Log counts** per filter, and look at what each removes, since one filter may be doing too much.
5. After filtering, **re-check coverage**: a filter can silently erase a whole slice (a language, a topic, hard examples).

## Quality-based selection with models

A model can score each item on **instruction following, correctness, clarity, and informativeness**. Use it cautiously:

- **Calibrate against human labels** on a sample first ([AI as a Judge](../ch03/ch03_4_ai_as_a_judge.md)).
- Beware of **bias toward the scorer's own style** and toward length.
- Keep **hard but valid** examples; the model may score them low because they are hard, not because they are bad.

## Selecting a subset

Sometimes less is more: a smaller, well-chosen subset can match a larger one. Selection approaches include quality scores, diversity sampling (pick items far apart in embedding space), and difficulty-based sampling (keep examples the current model finds hard). Validate on your held-out set.

## Document what you did

Record each rule, threshold, and tool version, with the number of items removed. The filter recipe is part of the dataset, and you will need it to reproduce or debug results.

## Takeaways

- Cleaning repairs items; filtering removes them. Check samples after every step and keep originals.
- Handle sensitive data by detecting, redacting or removing, and reviewing; never rely on redaction alone.
- Set thresholds by reading borderline items, log what each filter removes, and re-check coverage afterward.

## Self-check questions

1. When would you filter an item instead of cleaning it?
2. How can a quality filter damage coverage?
3. Why calibrate a model-based quality scorer against human labels?

## Hands-on tie-in with this roadmap

- [Day 145: Dataset curation](../../days/day141_day147/day145.md): cleaning and filtering for an SFT dataset.
- [Day 137: Data protection](../../days/day134_day140/day137.md): PII detection and redaction with tests.
- [Day 87: Security & access](../../days/day85_day91/day87.md): PII handling in a document pipeline.

Next: [Format Data](ch08_3_4_format_data.md)

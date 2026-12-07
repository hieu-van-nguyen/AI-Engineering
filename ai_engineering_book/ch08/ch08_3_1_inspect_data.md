# 8.3.1 Inspect Data

[Book index](../../ai_engineering_book.md) · [Data processing](ch08_3_data_processing.md) · Previous: [Data Processing](ch08_3_data_processing.md) · Next: [Deduplicate Data](ch08_3_2_deduplicate_data.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Learn what is in the dataset before changing it, using both statistics and reading examples.

## Why inspect first

Problems that wreck training (wrong labels, duplicated content, broken formatting, a sneaky shortcut) are often visible within minutes of looking at the data, and invisible in a loss curve. Time spent here is some of the best-spent time in a project.

## Read examples, a lot of them

- Read **a random sample** of 50 to 100 examples, end to end, as the model would see them.
- Read **the extremes**: the shortest, the longest, the most common, and the rarest.
- Read **examples the model gets wrong** after a pilot run.
- Read **both sides of any label**, especially borderline ones.
- Note issues in a **running list** with counts, then decide which to fix.

Ask for each example: Is the input realistic? Is the response correct and complete? Would I be comfortable if the model produced this in production?

## Compute simple statistics

| Statistic | What it reveals |
|-----------|-----------------|
| **Count and split sizes** | Whether you have what you think you have |
| **Length distribution** (characters, tokens) | Truncation risk; outliers; bimodal data from two sources |
| **Token counts** with the target model's tokenizer | Training cost and whether examples fit the context window |
| **Label or class distribution** | Imbalance ([Data Coverage](ch08_1_2_data_coverage.md)) |
| **Language and script mix** | Unexpected languages |
| **Source distribution** | Over-reliance on one source, author, or template |
| **Most common n-grams and prefixes** | Template artifacts such as every instruction starting the same way |
| **Duplicate rate** | Redundancy ([Deduplicate Data](ch08_3_2_deduplicate_data.md)) |
| **Missing or empty fields** | Broken records |
| **Format validity rate** | Share of records that parse correctly |
| **Response style metrics** (length, refusal rate, markdown use) | Hidden stylistic bias |

## Look for specific problems

| Problem | How to spot it |
|---------|----------------|
| **Wrong or inconsistent labels** | Read samples per class; compare near-identical inputs with different labels |
| **Shortcuts and spurious cues** | A label that correlates with length, a keyword, or a source (for example, positive examples always come from one source) |
| **Truncated text** | Examples ending mid-sentence; many examples at exactly the maximum length |
| **Boilerplate and markup** | Headers, footers, HTML, signatures, cookie banners |
| **Encoding problems** | Garbled characters, mixed encodings |
| **Sensitive data** | Emails, phone numbers, IDs, secrets, personal details ([Clean and Filter Data](ch08_3_3_clean_and_filter_data.md)) |
| **Benchmark or test contamination** | Training items that overlap with your evaluation set or public benchmarks ([Navigating Public Benchmarks](../ch04/ch04_2_3_navigating_public_benchmarks.md)) |
| **Prompt-format mismatch** | Training prompts that differ from what production sends |
| **Model-generated tells** | Repeated phrases, "As an AI" disclaimers, over-polished or over-long responses |

## Slice and compare

Break the data into slices (by source, task, language, length) and compare statistics and quality across slices. A problem often hides in one slice: a single source with bad formatting, or one task with wrong labels.

## Use visualization and clustering

- **Histograms** of lengths and scores.
- **Embedding the examples and clustering** them to see topics, find dense regions (possible duplicates), and find sparse regions (coverage gaps). Review a few examples per cluster.
- **Outlier detection** on embeddings or lengths, then read the outliers.

## Record what you learned

For each finding, note the issue, how many examples are affected, an example ID, and the planned action (fix, drop, relabel, collect more). This becomes the specification for the cleaning step.

## Takeaways

- Look before you change: read random and extreme samples, and compute counts, lengths, token counts, and distributions.
- Hunt for specific problems: wrong labels, shortcuts, truncation, boilerplate, sensitive data, contamination, and format mismatch.
- Slice, cluster, and record findings with counts to drive cleaning.

## Self-check questions

1. List six statistics you would compute on a new instruction dataset.
2. What is a spurious cue, and how would you find one?
3. Why look at data in slices?

## Hands-on tie-in with this roadmap

- [Day 145: Dataset curation](../../days/day141_day147/day145.md): inspect the dataset before cleaning.
- [Day 24: Dataset for evals](../../days/day22_day28/day24.md): look at every example in a small set.

Next: [Deduplicate Data](ch08_3_2_deduplicate_data.md)

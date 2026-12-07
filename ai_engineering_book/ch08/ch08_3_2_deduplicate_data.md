# 8.3.2 Deduplicate Data

[Book index](../../ai_engineering_book.md) · [Data processing](ch08_3_data_processing.md) · Previous: [Inspect Data](ch08_3_1_inspect_data.md) · Next: [Clean and Filter Data](ch08_3_3_clean_and_filter_data.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Remove exact and near-duplicate examples, and understand why duplicates hurt.

## Why duplicates hurt

| Problem | Effect |
|---------|--------|
| **Skewed weighting** | Repeated examples count many times, so the model overweights them |
| **Memorization** | Repeated text is more likely to be reproduced verbatim, including private or copyrighted text ([Information Extraction](../ch05/ch05_3_3_information_extraction.md)) |
| **Wasted compute** | You pay to train on the same thing again |
| **Misleading evaluation** | Duplicates across train and test inflate scores (leakage) |
| **Reduced diversity** | A large count hides a small amount of real information |

## Levels of duplication

| Level | Example |
|-------|---------|
| **Exact duplicate** | Identical text |
| **Normalized duplicate** | Same after lowercasing and trimming whitespace |
| **Near duplicate** | Small edits: a changed word, a different date, reformatting |
| **Semantic duplicate** | Different words, same meaning (paraphrases) |
| **Duplicate at different granularity** | The same paragraph appears in many documents; the same question appears with different answers |

Decide which level you want to remove. Removing semantic duplicates is the most aggressive and can drop useful variety.

## Technique 1: exact and normalized matching

1. **Normalize**: lowercase, trim, collapse whitespace, strip markup.
2. **Hash** each normalized item (any standard hash).
3. **Group by hash** and keep one per group.

Example: rows `"Reset my password"`, `"reset my password "` (trailing space), `"Where is my order?"`, `"Reset my password"`. Raw uniqueness is 3 distinct strings; after normalization it is **2** (illustrative). Hashing is fast and scales to very large sets.

## Technique 2: near-duplicate detection

Compare overlap of word or character **n-grams (shingles)**.

Jaccard similarity of two sets A and B is |A ∩ B| / |A ∪ B|.

Worked example with word sets: "the cat sat on the mat" has {the, cat, sat, on, mat}; "the cat sat on a mat" has {the, cat, sat, on, a, mat}. The intersection has 5 items, the union has 6, so Jaccard = 5/6, about **0.83**. With a threshold such as 0.8, these would be flagged as near duplicates. (Illustrative; choose thresholds by reading pairs near the boundary.)

Comparing every pair is too slow for big datasets (the number of pairs grows with the square of the count), so use **approximate methods**:

- **MinHash with locality-sensitive hashing (LSH):** compact signatures whose agreement approximates Jaccard similarity, and bucketing so that only likely-similar items are compared.
- **SimHash and similar fingerprints** for fast near matching.
- **Suffix-array or substring matching** to find long repeated spans across documents (useful for pretraining text).

## Technique 3: semantic deduplication

1. **Embed** each item with an embedding model.
2. Find items whose **cosine similarity** exceeds a threshold, with an approximate nearest-neighbor index for scale ([Retrieval Algorithms](../ch06/ch06_1_2_retrieval_algorithms.md)).
3. Keep one representative per cluster, or the best by a quality score.

This catches paraphrases but also merges items that are similar yet meaningfully different (for example, the same question with different required answers). Review samples of merged pairs.

## Choosing what to keep

Among a duplicate group, keep the item that is:

- **Highest quality** (by your score or rules).
- **Most complete** and best formatted.
- **From the most trusted source**.
- Or simply the first, if they are truly identical.

## Where to deduplicate

- **Within the training set**, to reduce redundancy.
- **Between training and evaluation sets**, which is mandatory to prevent leakage. Remove from **training** any item that matches the test set, never the reverse.
- **Against public benchmarks** you plan to report on, to limit contamination ([Navigating Public Benchmarks](../ch04/ch04_2_3_navigating_public_benchmarks.md)).
- **Across sources and over time**, when new data is appended (see [Day 72: Incremental ingestion](../../days/day71_day77/day72.md)).

## Special cases

- **Same input, different outputs:** a conflict, not a duplicate. Resolve it (relabel, drop, or keep the better one).
- **Intentional repetition:** sometimes upweighting a key example is deliberate; do it by explicit sampling weights, not accidental duplicates.
- **Augmented variants:** deduplicate across them, and keep all variants of one source example in the same split ([Traditional Data Synthesis Techniques](ch08_2_2_traditional_data_synthesis_techniques.md)).

## Practical checklist

- [ ] Normalize, then remove exact duplicates.
- [ ] Run near-duplicate detection with a threshold validated by eye.
- [ ] Consider semantic dedup for synthetic data, where paraphrase collapse is common.
- [ ] Remove train items that overlap with evaluation data.
- [ ] Log how many items each step removed.
- [ ] Re-count after deduplication, since effective size is smaller than raw size.

## Takeaways

- Duplicates skew training, encourage memorization, waste compute, and cause evaluation leakage.
- Use exact hashing after normalization, approximate near-duplicate methods (MinHash with LSH), and semantic dedup when needed.
- Always deduplicate train against test, and validate thresholds by reading borderline pairs.

## Self-check questions

1. Compute the Jaccard similarity of {a, b, c, d} and {b, c, d, e}.
2. Why is comparing all pairs impractical, and what replaces it?
3. Why remove overlap from the training set rather than from the test set?

## Hands-on tie-in with this roadmap

- [Day 145: Dataset curation](../../days/day141_day147/day145.md): deduplicate an SFT dataset and report counts.
- [Day 72: Incremental ingestion](../../days/day71_day77/day72.md): hashing and upserts to avoid duplicate documents.

Next: [Clean and Filter Data](ch08_3_3_clean_and_filter_data.md)

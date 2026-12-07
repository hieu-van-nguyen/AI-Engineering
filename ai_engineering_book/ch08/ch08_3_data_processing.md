# 8.3 Data Processing

[Book index](../../ai_engineering_book.md) · Previous: [Model Distillation](ch08_2_4_model_distillation.md) · Next: [Inspect Data](ch08_3_1_inspect_data.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Once you have collected or generated data, it must be **processed** before training: look at it, remove repeats, clean and filter it, and put it in the format the training stack expects. These steps are unglamorous and decide a lot of the final quality.

## The processing pipeline

```
Raw data
  -> Inspect          (understand it; find problems)
  -> Deduplicate      (remove exact and near duplicates)
  -> Clean and filter (fix or drop bad, sensitive, or off-task items)
  -> Format           (templates, schemas, tokenization, splits)
  -> Training-ready data
```

The order can vary. For example, cleaning before deduplication helps duplicates match, and a final inspection after all steps verifies nothing broke.

## Principles

1. **Keep the raw data untouched** and make processing a **script** you can rerun, rather than manual edits.
2. **Version the output** and record the steps and parameters (the "recipe").
3. **Log what each step removes** (counts and examples), so you can see whether a filter is too aggressive.
4. **Process before splitting** only for steps that cannot leak (dedup across the whole set to prevent train and test overlap); do **statistics-based steps** such as computing normalization constants on the training portion only.
5. **Re-inspect** after processing.
6. **Work in a small sample first**, then scale.
7. Treat sensitive data carefully at every step (see [Data Acquisition and Annotation](ch08_1_4_data_acquisition_and_annotation.md)).

## What this section covers

| Topic | Question |
|-------|----------|
| [Inspect Data](ch08_3_1_inspect_data.md) | How do you find out what is really in your dataset? |
| [Deduplicate Data](ch08_3_2_deduplicate_data.md) | How do you remove exact and near duplicates, and why does it matter? |
| [Clean and Filter Data](ch08_3_3_clean_and_filter_data.md) | How do you remove noise, sensitive content, and low-quality items? |
| [Format Data](ch08_3_4_format_data.md) | How do you shape examples for the training framework? |

## Self-check questions

1. Why keep raw data untouched and processing scripted?
2. Why log what each step removes?

## Hands-on tie-in with this roadmap

- [Day 145: Dataset curation](../../days/day141_day147/day145.md): cleaning, dedup, formats, and splits.
- [Day 72: Incremental ingestion](../../days/day71_day77/day72.md): hashing and versioning in an ingestion pipeline.

Next: [Inspect Data](ch08_3_1_inspect_data.md)

# Day 5: Pandas

[Roadmap](../../README.md) · Previous: [Day 4](day4.md) · Next: [Day 6](day6.md)

**Focus:** Pandas
**Time box:** ~1.5–2 hrs
**Deliverable:** notebook cleaning a public CSV dataset with 5 documented transformations

## Goal

Be fast at inspecting and cleaning tabular data. Building eval sets, labeling data, and analyzing results all happen in DataFrames.

## Checklist

### 1. Setup and dataset (~15 min)

- [ ] `uv add pandas`.
- [ ] Pick a public CSV dataset with messy values (e.g., a Kaggle/data.gov style dataset; choose one with missing values, mixed types, and duplicates). Save it under `m1-foundations/data/` and note the source and license in `m1-foundations/data/README.md`.
- [ ] Create `m1-foundations/day5_pandas.ipynb`.

### 2. Explore (~20 min)

- [ ] `df.head()`, `df.info()`, `df.describe(include="all")`, `df.shape`, `df.dtypes`.
- [ ] Count missing values: `df.isna().sum()`; count duplicates: `df.duplicated().sum()`.
- [ ] Write 3 observations about data problems in a markdown cell.

### 3. Core operations (~30 min)

- [ ] Selection: `loc`, `iloc`, boolean filtering, `query`.
- [ ] Column ops: create new columns, `assign`, `apply` vs vectorized string ops (`.str`).
- [ ] `groupby` + `agg` with multiple aggregations; `value_counts`; `sort_values`.
- [ ] Joins: `merge` two small DataFrames (inner vs left); verify row counts before/after.
- [ ] Reshape: one `pivot_table` or `melt`.

### 4. Main deliverable: 5 documented transformations (~35 min)

Each transformation gets: a markdown cell explaining WHY, the code, and a before/after check (row count, null count, or dtype).

- [ ] 1. Fix dtypes (dates to `datetime`, numeric strings to numbers, categories).
- [ ] 2. Handle missing values (drop or impute) with a written justification per column.
- [ ] 3. Remove duplicates (define what "duplicate" means for this dataset).
- [ ] 4. Standardize text (strip, lowercase, unify category spellings).
- [ ] 5. Create one derived feature (e.g., month, length of text, ratio) and one outlier check.
- [ ] Save the result: `df.to_csv("data/clean.csv", index=False)`; reload and confirm it matches.

### 5. Wrap-up (~10 min)

- [ ] Add a final summary cell: rows before/after, columns changed.
- [ ] 3 bullets in `notes/pandas.md`: the most useful functions, one gotcha (e.g., chained assignment / `SettingWithCopyWarning`), one thing to ask the data owner.
- [ ] Journal entry.

## Definition of Done

- [ ] Notebook runs top to bottom from a fresh kernel.
- [ ] 5 transformations, each with rationale and before/after evidence.
- [ ] Clean CSV written and reloadable.
- [ ] Data source recorded; no sensitive or proprietary data used.

Next: [Day 6: Mini project](day6.md)

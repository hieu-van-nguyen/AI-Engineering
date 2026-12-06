# Day 38: Tabular mini project

[Roadmap](../../README.md) · Previous: [Day 37](day37.md) · Next: [Day 39](day39.md)

**Focus:** Tabular mini project
**Time box:** ~1.5–2 hrs
**Deliverable:** notebook + results summary

## Goal

Apply Week 5 end to end on one tabular problem, with careful feature engineering and a boosted-tree baseline you can defend.

## Checklist

### Choose data and frame the problem (~20 min)

- [ ] Pick a public churn, credit-default, or fraud-style dataset; record source and license in `m2-ml-dl/project_tabular/README.md`. No private or company data.
- [ ] Write the problem statement, the target, the primary metric (from Day 37), and a trivial baseline (majority class or simple rule).

### Explore and engineer features (~40 min)

- [ ] Inspect missing values, class balance, and leakage candidates (columns that would not exist at prediction time); remove them and write down why.
- [ ] Create 3–5 engineered features (ratios, counts, date parts, binned values) and record which ones help.
- [ ] Build a `ColumnTransformer` pipeline: imputation, scaling for numeric, one-hot or target-safe encoding for categorical.

### Models and validation (~35 min)

- [ ] Run stratified cross-validation for the baseline, logistic regression, and a boosted-tree model.
- [ ] Tune a few hyperparameters with a small randomized search; keep the test set untouched until the end.
- [ ] Pick the threshold using validation data and the cost trade-off; evaluate once on the test set.

### Report (~15 min)

- [ ] Write `results.md`: metric table, confusion matrix, top features, two example errors with a guess at the cause, and limits of the dataset.
- [ ] Journal entry.

## Definition of Done

- [ ] Notebook runs top to bottom from a fresh kernel with fixed seeds.
- [ ] Boosted model beats the trivial baseline on the chosen metric with cross-validated evidence.
- [ ] Test set evaluated exactly once; leakage check written down.
- [ ] `results.md` summarizes the result and its limits.

## Gotchas

- If your score looks too good, suspect leakage before celebrating.

Next: [Day 39: Neurons & backprop](day39.md)

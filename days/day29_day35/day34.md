# Day 34: ML Workflow

[Roadmap](../../README.md) · Previous: [Day 33](day33.md) · Next: [Day 35](day35.md)

**Focus:** ML workflow
**Time box:** ~1.5–2 hrs
**Deliverable:** notebook with learning curves on a toy dataset

## Goal

Learn the standard machine-learning workflow (split, train, validate, test) and the failure modes you must recognize: overfitting, underfitting, bias/variance, and data leakage.

## Checklist

### 1. Read/watch (~30 min)

- [ ] Read the scikit-learn user guide sections on cross-validation and on model selection/evaluation (search the current docs).
- [ ] Watch a StatQuest video on bias and variance and one on cross-validation.
- [ ] Notes in `notes/ml-workflow.md`.

### 2. Concepts to explain (~20 min)

- [ ] Train / validation / test split: the role of each, and why the test set is used once.
- [ ] Overfitting vs underfitting, and how each shows up in train vs validation scores.
- [ ] Bias vs variance in plain English.
- [ ] Cross-validation (k-fold): why and when.
- [ ] Data leakage: three examples (scaling on the full dataset, duplicates across splits, using future information).
- [ ] Parallel to Month 1: how the dev/hold-out split in Day 26 is the same idea.

### 3. Notebook (~50 min)

Create `m2-ml-dl/day34_ml_workflow.ipynb`:

- [ ] Generate a toy regression dataset (a noisy sine curve) with a fixed seed; split into train/validation/test.
- [ ] Fit polynomial models of degree 1, 3, 9, and 15 (scikit-learn `PolynomialFeatures` + `LinearRegression`); plot fits and report train and validation error for each.
- [ ] Plot a **validation curve**: error vs model complexity (degree 1–15). Mark the best degree.
- [ ] Plot a **learning curve**: error vs training-set size for a simple and a complex model. Explain what each shows (high bias vs high variance).
- [ ] Run 5-fold cross-validation for the best degree and report mean ± std.
- [ ] Show leakage: fit a `StandardScaler` on all data before splitting vs inside a `Pipeline`; compare scores and explain the difference.
- [ ] Show how regularization (Ridge) reduces overfitting for degree 15; plot error vs alpha.
- [ ] Evaluate on the test set **once** for your chosen model and record the number.

### 4. Wrap-up (~15 min)

- [ ] Write a 5-item "ML hygiene checklist" in `notes/ml-workflow.md` (split first, pipelines, seed, baseline, test set once).
- [ ] 5 flashcards; journal entry.

## Definition of Done

- [ ] Validation curve and learning curve plotted with written interpretations.
- [ ] Leakage example demonstrated and explained.
- [ ] Test set evaluated only once; number recorded.
- [ ] Hygiene checklist written.

## Gotchas

- If you tune on the test set, it is no longer a test set.
- Always compare against a trivial baseline (predict the mean) before trusting a model.

Next: [Day 35: Linear/logistic regression](day35.md)

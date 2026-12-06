# Day 36: Trees & ensembles

[Roadmap](../../README.md) · Previous: [Day 35](../day29_day35/day35.md) · Next: [Day 37](day37.md)

**Focus:** Trees & ensembles
**Time box:** ~1.5–2 hrs
**Deliverable:** tabular model with cross-validation

## Goal

Learn tree-based models, the workhorses for tabular data, and see why boosted trees are the baseline to beat before reaching for neural networks.

## Checklist

### Read/watch (~25 min)

- [ ] Watch StatQuest on decision trees, random forests, and gradient boosting (search for the current videos).
- [ ] In `notes/trees.md`, write one paragraph each on how a tree splits (impurity/Gini), why a single tree overfits, bagging, and boosting.

### Decision tree and random forest (~35 min)

- [ ] Create `m2-ml-dl/day36_trees.ipynb`; load a tabular dataset (e.g., scikit-learn's breast cancer or a public churn-style CSV) and split train/test with a fixed seed.
- [ ] Fit a `DecisionTreeClassifier` at depths 1, 3, 5, 10, and unlimited; plot train vs validation accuracy and mark where it starts to overfit.
- [ ] Fit a `RandomForestClassifier`; compare to the best single tree.
- [ ] Plot feature importances and note why impurity-based importances can mislead (correlated or high-cardinality features).

### Gradient boosting (~30 min)

- [ ] Install and fit XGBoost or LightGBM (`uv add xgboost` or `uv add lightgbm`) with early stopping on a validation set.
- [ ] Tune 3 hyperparameters by hand (learning rate, depth, number of trees) and record a small results table.
- [ ] Compare random forest vs boosting on accuracy, training time, and prediction time.

### Cross-validation (~20 min)

- [ ] Run 5-fold stratified cross-validation for logistic regression (Day 35), random forest, and boosting inside a `Pipeline`; report mean ± std.
- [ ] Write 3 sentences on which model you would pick and why.

## Definition of Done

- [ ] Notebook compares single tree, forest, and boosted model with train/validation curves.
- [ ] Cross-validated scores (mean ± std) recorded for all three plus the logistic regression baseline.
- [ ] `notes/trees.md` explains bagging vs boosting in your own words.
- [ ] You can name two hyperparameters that control overfitting in trees.

## Gotchas

- Fit scalers, encoders, and imputers inside the pipeline so cross-validation does not leak.
- Trees do not need feature scaling; do not waste time on it here.

Next: [Day 37: Review + metrics](day37.md)

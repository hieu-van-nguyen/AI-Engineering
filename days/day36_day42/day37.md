# Day 37: Review + metrics

[Roadmap](../../README.md) · Previous: [Day 36](day36.md) · Next: [Day 38](day38.md)

**Focus:** Review + metrics
**Time box:** ~1–2 hrs (review day)
**Deliverable:** `notes/metrics.md` + `notes/week5.md`

## Goal

Learn how to choose and read evaluation metrics for classifiers, then consolidate Week 5.

## Checklist

### Metrics concepts (~35 min)

- [ ] Read the scikit-learn user guide section on classification metrics and watch StatQuest on ROC/AUC and on precision/recall (search current versions).
- [ ] In `notes/metrics.md`, define in your own words: accuracy, precision, recall, F1, specificity, ROC-AUC, PR-AUC, log loss, and calibration.
- [ ] Write a "which metric when" table: balanced classes, rare positives (fraud), costly false negatives (medical), ranking quality, probability quality.

### Hands-on (~35 min)

- [ ] Create `m2-ml-dl/day37_metrics.ipynb` and reuse your Day 36 boosted model on an imbalanced dataset (or subsample positives to about 5%).
- [ ] Show that a model predicting "always negative" gets high accuracy and zero recall.
- [ ] Compute the confusion matrix, precision, recall, and F1 at the default 0.5 threshold, then sweep the threshold and plot precision and recall against it.
- [ ] Plot ROC and precision-recall curves; report ROC-AUC and PR-AUC and explain why PR-AUC is more informative here.
- [ ] Plot a calibration curve; try `CalibratedClassifierCV` and compare Brier scores.
- [ ] Connect to Month 1: write how precision/recall map to your ticket-triage "urgent recall" target.

### Week 5 review (~25 min)

- [ ] Create `notes/week5.md`: what you built Days 31–37, 5 key learnings, 5 flashcards each for math and metrics, open questions.
- [ ] Self-check without notes: write the logistic-regression gradient, explain a learning curve, and explain leakage.
- [ ] Tick Days 29–37 in `notes/progress.md`; commit when clean (check `git status` first).

## Definition of Done

- [ ] `notes/metrics.md` contains definitions and the which-metric-when table.
- [ ] Notebook shows the always-negative trap, threshold sweep, ROC/PR curves, and calibration.
- [ ] `notes/week5.md` written with flashcards and open questions.

## Gotchas

- Pick the metric and threshold from the cost of errors, not from what makes the number look best.
- Never choose a threshold on the test set.

Next: [Day 38: Tabular mini project](day38.md)

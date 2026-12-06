# Day 35: Linear/Logistic Regression

[Roadmap](../../README.md) · Previous: [Day 34](day34.md) · Next: [Day 36](../day36_day42/day36.md)

**Focus:** Linear/logistic regression
**Time box:** ~1.5–2 hrs
**Deliverable:** both versions match on the same data

## Goal

Implement linear and logistic regression with scikit-learn and from scratch in NumPy, using gradient descent, and confirm that the two agree. This is the simplest complete example of how neural networks train.

## Checklist

### 1. Read/watch (~25 min)

- [ ] Watch StatQuest on linear regression and on logistic regression (search for the current versions).
- [ ] Notes in `notes/regression.md`: model, loss, gradient, prediction for each.

### 2. Concepts to explain (~15 min)

- [ ] Linear regression: `ŷ = Xw + b`, mean squared error, and its gradient (Day 32 chain rule).
- [ ] Logistic regression: sigmoid, probability output, binary cross-entropy loss (Day 33), decision threshold.
- [ ] Why feature scaling helps gradient descent.
- [ ] Regularization (L2) as a penalty on weights.
- [ ] How a single logistic unit is the building block of a neural network.

### 3. Linear regression, two ways (~30 min)

Create `m2-ml-dl/day35_regression.ipynb` with a fixed seed:

- [ ] Generate data `y = 3x₁ − 2x₂ + 5 + noise`; split into train and test.
- [ ] scikit-learn: fit `LinearRegression`; record coefficients, intercept, and test RMSE.
- [ ] NumPy: implement fit by gradient descent (vectorized, no loops over samples); plot the loss curve.
- [ ] NumPy: also solve with the normal equation (`np.linalg.solve`) and compare.
- [ ] Assert that all three agree (`np.allclose` with a sensible tolerance) and that the coefficients are near the true values.

### 4. Logistic regression, two ways (~35 min)

- [ ] Use a real small dataset (e.g., scikit-learn's breast cancer dataset), standardized inside a `Pipeline`.
- [ ] scikit-learn: fit `LogisticRegression`; record test accuracy, precision, recall.
- [ ] NumPy: implement `sigmoid`, binary cross-entropy, its gradient, and training by gradient descent with a stable sigmoid.
- [ ] Assert that predictions agree with scikit-learn for at least 95% of test samples (use the same regularization, or none, for a fair comparison) and the accuracies are within about 2 points.
- [ ] Plot loss vs iterations and the decision boundary on a 2-feature version.
- [ ] Record what changes with a lower and higher learning rate, and with L2 regularization.

### 5. Wrap-up (~15 min)

- [ ] Write a short comparison table (sklearn vs NumPy: parameters, metrics, runtime) in the notebook.
- [ ] 5 flashcards in `notes/regression.md`; journal entry.
- [ ] Tick Days 29–35 in `notes/progress.md`.

## Definition of Done

- [ ] Linear regression: scikit-learn, gradient descent, and normal equation agree, with asserts.
- [ ] Logistic regression: scratch and scikit-learn predictions agree within tolerance.
- [ ] Loss curves plotted; learning-rate effects noted.
- [ ] You can write the gradient of the logistic loss from memory: `Xᵀ(σ(Xw) − y) / n`.

## Gotchas

- Exact weight equality isn't expected for logistic regression: scikit-learn's solver and regularization defaults differ. Compare predictions and metrics.
- Standardize features before gradient descent, or convergence will be very slow.

Next: [Day 36: Trees & ensembles](../day36_day42/day36.md)

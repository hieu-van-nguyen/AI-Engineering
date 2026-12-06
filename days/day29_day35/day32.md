# Day 32: Calculus & Gradients

[Roadmap](../../README.md) · Previous: [Day 31](day31.md) · Next: [Day 33](day33.md)

**Focus:** Calculus & gradients
**Time box:** ~1.5–2 hrs
**Deliverable:** gradient descent for a quadratic implemented in NumPy

## Goal

Understand derivatives, the chain rule, and gradient descent well enough to explain how a neural network learns.

## Checklist

### 1. Watch/read (~35 min)

- [ ] Watch the 3Blue1Brown *Essence of Calculus* chapters on derivatives and the chain rule, and the neural-network series chapter on gradient descent (search for the current playlists).
- [ ] Notes in `notes/calculus.md`: derivative as slope, partial derivative, gradient as the direction of steepest increase.

### 2. Concepts to explain (~20 min)

In your own words, with a tiny example each:

- [ ] Derivative as "how much the output changes per tiny input change".
- [ ] The gradient of a function of several variables.
- [ ] The chain rule, with `f(g(x))`. Why backpropagation is repeated chain rule.
- [ ] Learning rate: what happens when it is too small or too large.
- [ ] Local minimum vs global minimum vs saddle point (just the idea).

### 3. Implement gradient descent (~40 min)

Create `m2-ml-dl/day32_gradient_descent.ipynb`:

- [ ] Define `f(x) = (x − 3)² + 1` and its derivative by hand; plot f.
- [ ] Verify your derivative against a numerical derivative `(f(x+h) − f(x−h)) / 2h` with `np.allclose`.
- [ ] Implement gradient descent in NumPy: start at x=−5, step `x -= lr * grad`, for N steps; record the path.
- [ ] Plot the loss over steps for lr = 0.01, 0.1, 0.9, and 1.1; write one line on each behavior (slow, good, oscillating, diverging).
- [ ] Extend to two variables, `f(x, y) = x² + 3y²`; implement the gradient, run it, and plot the path on a contour plot.
- [ ] Add a stopping rule (gradient norm below a tolerance) and report the number of steps.

### 4. Chain rule check (~15 min)

- [ ] Take `L = (w·x + b − y)²` for scalar values; derive `dL/dw` and `dL/db` by hand using the chain rule.
- [ ] Verify numerically in code. This is the core of linear regression training (Day 35).

### 5. Wrap-up (~10 min)

- [ ] 5 flashcards in `notes/calculus.md`; journal entry.

## Definition of Done

- [ ] Gradient descent finds the minimum of the quadratic, and your analytic gradient matches the numerical one.
- [ ] Learning-rate experiment plotted with a one-line explanation per run.
- [ ] You can explain how the chain rule produces the gradient for `L = (w·x + b − y)²`.

## Gotchas

- Diverging loss is usually a learning rate that is too high, not a bug in the math. Check that first.
- Use `h` around 1e-5 for numerical derivatives; much smaller values hit floating-point error.

Next: [Day 33: Probability & stats](day33.md)

# Day 39: Neurons & backprop

[Roadmap](../../README.md) · Previous: [Day 38](day38.md) · Next: [Day 40](day40.md)

**Focus:** Neurons & backprop
**Time box:** ~1.5–2 hrs
**Deliverable:** notes with a hand-computed backprop example

## Goal

Understand neurons, computational graphs, and backpropagation well enough to compute a backward pass by hand before you code it tomorrow.

## Checklist

### Watch (~50 min)

- [ ] Watch Andrej Karpathy's *The spelled-out intro to neural networks and backpropagation: building micrograd* (search for the current video) and pause to follow the derivatives.
- [ ] Keep `notes/backprop.md` open and write the key idea of each section in one sentence.

### Hand-computed example (~30 min)

- [ ] Pick a tiny graph: `x1, x2` inputs, `w1, w2, b` parameters, `n = x1*w1 + x2*w2 + b`, `o = tanh(n)`, loss `L = (o - y)²`.
- [ ] Choose concrete numbers and compute the forward pass on paper to 4 decimals.
- [ ] Compute every local derivative and apply the chain rule backward to get `dL/dw1`, `dL/dw2`, `dL/db`; write it in `notes/backprop.md` with a drawn graph (photo or ASCII).
- [ ] Verify one gradient numerically with a small nudge `(L(w+h) − L(w−h)) / 2h`.

### Concepts to explain (~20 min)

- [ ] Why gradients add when a value is used in several places.
- [ ] What a computational graph stores during the forward pass and why backprop needs it.
- [ ] Why activation functions must be non-linear (what collapses without them).
- [ ] How one training step works: forward, loss, backward, update, zero the gradients.

## Definition of Done

- [ ] `notes/backprop.md` has the graph, forward values, backward derivatives, and the numeric check agreeing to about 4 decimals.
- [ ] You can explain the four concepts without looking at notes.

## Gotchas

- Watching passively teaches little; pause the video and predict the next line before it appears.

Next: [Day 40: Build micrograd](day40.md)

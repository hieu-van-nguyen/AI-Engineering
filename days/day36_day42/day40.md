# Day 40: Build micrograd

[Roadmap](../../README.md) · Previous: [Day 39](day39.md) · Next: [Day 41](day41.md)

**Focus:** Build micrograd
**Time box:** ~2 hrs
**Deliverable:** passing tests that match PyTorch gradients on simple expressions

## Goal

Build a tiny scalar autograd engine and a small neural net on top of it, with tests proving your gradients match PyTorch.

## Checklist

### Build the engine (~50 min)

- [ ] Create `m2-ml-dl/micrograd/engine.py` with a `Value` class holding `data`, `grad`, `_prev`, and `_backward`.
- [ ] Implement `+`, `*`, `-`, `/`, `**` (constant exponent), `exp`, `log`, `tanh`, and `relu`, including reflected operators (`2 * x`).
- [ ] Implement `backward()` with a topological sort so each node's gradient is computed once, accumulating with `+=`.

### Neural net layer (~25 min)

- [ ] Add `micrograd/nn.py` with `Neuron`, `Layer`, and `MLP` built from `Value`, plus a `parameters()` method.
- [ ] Train the MLP on a tiny 2-D dataset (e.g., two moons) with gradient descent; plot the loss falling and the decision boundary.

### Tests against PyTorch (~35 min)

- [ ] `uv add --dev pytest torch`; create `tests/test_engine.py`.
- [ ] Test at least 6 expressions (sums, products, tanh, relu, shared variables like `a*a + a`, and a small composite) comparing `grad` to PyTorch autograd with `pytest.approx`.
- [ ] Test a 2-layer MLP forward and backward against an equivalent PyTorch module using identical weights.
- [ ] Run `uv run pytest -q`.

## Definition of Done

- [ ] Engine supports the listed operations and passes all PyTorch comparisons.
- [ ] Small MLP trains and the loss curve and decision boundary are saved.
- [ ] You can explain why gradients are accumulated with `+=`.

## Gotchas

- Forgetting to zero gradients between steps is the classic bug; add a `zero_grad` step to your loop.
- Do not build a topological sort by recursion on large graphs without a visited set.

Next: [Day 41: PyTorch basics](day41.md)

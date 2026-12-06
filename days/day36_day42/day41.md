# Day 41: PyTorch basics

[Roadmap](../../README.md) · Previous: [Day 40](day40.md) · Next: [Day 42](day42.md)

**Focus:** PyTorch basics
**Time box:** ~1.5–2 hrs
**Deliverable:** MLP on MNIST reaching >97% accuracy

## Goal

Move from scratch to PyTorch: tensors, autograd, `nn.Module`, optimizers, and `DataLoader`, ending with an MLP that classifies MNIST.

## Checklist

### Tensors and autograd (~30 min)

- [ ] `uv add torch torchvision` (use your approved package mirror if needed); check `torch.__version__` and device availability (`cpu`, `cuda`, or `mps`).
- [ ] In `m2-ml-dl/day41_pytorch.ipynb`, practice creating tensors, indexing, broadcasting, `requires_grad`, and `.backward()`; reproduce a Day 40 gradient in two lines.

### Build the training loop (~45 min)

- [ ] Load MNIST with `torchvision.datasets` into a `DataLoader` (batch size 64–128) with normalization; hold out 10% for validation.
- [ ] Define an `nn.Module` MLP (e.g., 784 → 256 → 128 → 10) with ReLU.
- [ ] Write the loop by hand: forward, `CrossEntropyLoss`, `optimizer.zero_grad()`, `loss.backward()`, `optimizer.step()`; log loss and accuracy per epoch.
- [ ] Add `model.train()` / `model.eval()` and `torch.no_grad()` for evaluation.

### Reach the target (~25 min)

- [ ] Train until validation accuracy exceeds 97%; record epochs and wall-clock time.
- [ ] Save and reload the model (`state_dict`) and confirm identical predictions.
- [ ] Show 10 misclassified digits and guess why.

### Wrap-up (~10 min)

- [ ] Write 5 flashcards (tensor shapes, `train` vs `eval`, why `zero_grad`, what `DataLoader` does, what `state_dict` is); journal entry.

## Definition of Done

- [ ] MLP reaches more than 97% test accuracy with a hand-written loop.
- [ ] Model saved and reloaded with matching predictions.
- [ ] Training and validation curves plotted.

## Gotchas

- Forgetting `model.eval()` and `torch.no_grad()` at evaluation time quietly changes results for dropout/batch norm and wastes memory.
- Set seeds, but expect small run-to-run differences on GPU.

Next: [Day 42: Training mechanics](day42.md)

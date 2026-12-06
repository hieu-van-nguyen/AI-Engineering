# Day 59: Cleanup + write-up

[Roadmap](../../README.md) · Previous: [Day 58](day58.md) · Next: [Day 60](day60.md)

**Focus:** Cleanup + write-up
**Time box:** ~1.5–2 hrs
**Deliverable:** clean repo section

## Goal

Make Month 2 code reproducible and understandable for a stranger.

## Checklist

### Inventory and structure (~25 min)

- [ ] List everything in `m2-ml-dl/` and group by topic (math, tabular, micrograd, PyTorch, nanoGPT, Hugging Face, fine-tuning, local inference).
- [ ] Move stray notebooks into topic folders and delete dead files.

### Reproducibility (~40 min)

- [ ] Ensure one `pyproject.toml` and committed `uv.lock` (or a `requirements.txt` with pinned versions) can recreate the environment; test in a fresh virtual environment.
- [ ] Make notebooks run top to bottom after "Restart and run all"; fix hidden state and hard-coded paths.
- [ ] Add seeds and record package versions at the top of each notebook.
- [ ] Strip large outputs and clear secrets from notebooks before committing (check with `git diff`).

### Documentation (~30 min)

- [ ] Write a README per topic folder: purpose, how to run, expected output, and runtime.
- [ ] Write a top-level `m2-ml-dl/README.md` with a table of contents and one-line results (key metrics from MNIST, nanoGPT, fine-tuning).
- [ ] Run `uv run ruff check .` and tests.

## Definition of Done

- [ ] Fresh environment can run at least three notebooks from the README instructions.
- [ ] Each topic folder has a README; the top-level index exists.
- [ ] No secrets, no large binaries, and tests/lint pass.

## Gotchas

- Do not commit model weights or datasets; document how to download them.

Next: [Day 60: Milestone 2](day60.md)

# Day 88: CI evals

[Roadmap](../../README.md) · Previous: [Day 87](day87.md) · Next: [Day 89](day89.md)

**Focus:** CI evals
**Time box:** ~1.5–2 hrs
**Deliverable:** GitHub Actions job with thresholds

## Goal

Run retrieval and answer evals automatically on every pull request and fail on regressions.

## Checklist

### Prepare (~25 min)

- [ ] Create a CI-sized eval subset (about 20 questions, including unanswerable and hard ones) and set thresholds slightly below your current metrics (for example recall@5, faithfulness, refusal accuracy).
- [ ] Make the eval script exit non-zero when a threshold fails, and print a comparison against the stored baseline.

### Workflow (~55 min)

- [ ] Create a GitHub Actions workflow (or your company's CI) with jobs: lint and types, offline tests, retrieval eval (cheap, no generation), and answer eval (runs only when secrets exist, not on forks).
- [ ] Read keys from repository secrets only; set minimal workflow permissions; pin third-party actions.
- [ ] Upload reports as artifacts and write a summary table to the job summary.

### Prove it (~30 min)

- [ ] Open a PR that degrades quality (for example worse chunk size) and confirm the job fails.
- [ ] Record CI runtime and cost per run; set a schedule for the full eval (nightly or weekly).

## Definition of Done

- [ ] CI runs offline tests and eval subset with thresholds; a failing PR blocks as expected.
- [ ] No secrets in workflow files or logs; cost per run recorded.

## Gotchas

- Flaky thresholds teach people to ignore CI; set them with margin and re-run to measure noise.

Next: [Day 89: Docs & demo](day89.md)

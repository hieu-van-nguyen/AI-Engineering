# Day 25: Eval Harness v1

[Roadmap](../../README.md) · Previous: [Day 24](day24.md) · Next: [Day 26](day26.md)

**Focus:** Eval harness v1
**Time box:** ~1.5–2 hrs
**Deliverable:** baseline score recorded

## Goal

Build a script that runs the pipeline over the eval set and computes accuracy and exact-match, then record your baseline so every future change can be compared against it.

## Checklist

### 1. Design the harness (~15 min)

- [ ] In `m1-foundations/project1/evals/README.md`, write what one eval run produces: per-example results, aggregate metrics, config (prompt version/hash, model name, date).
- [ ] Decide how each field is scored: exact match for `category`, `priority`, `needs_human`; failures count as wrong (not skipped).

### 2. Implement `run_eval.py` (~45 min)

- [ ] Load `eval_set_v1.jsonl` and run `triage_ticket` on each example (concurrently with a semaphore from Day 3, e.g., 5 at a time).
- [ ] Record per example: predicted fields, correct/incorrect per field, attempts, latency, tokens, error type if any.
- [ ] Write results to `evals/runs/<timestamp>.jsonl` and a summary to `evals/runs/<timestamp>.json`.
- [ ] Store in the summary: model name, prompt name/version/hash, dataset file, git commit (if available), date.
- [ ] Add a `--limit N` flag for quick runs and a `--cache` option that saves model outputs so reruns of the scoring code don't cost tokens.

### 3. Metrics (~25 min)

- [ ] Overall accuracy per field and exact-match across all three fields.
- [ ] Per-class precision/recall for `category` and recall for `urgent`/high priority.
- [ ] Confusion matrix for `category` (print or save as a table).
- [ ] Slice results by `tags` (hard cases vs normal).
- [ ] Parse/validation failure rate and mean attempts.
- [ ] Mean latency, p95 latency, and estimated cost per 1,000 tickets (record the price date).

### 4. Record the baseline (~20 min)

- [ ] Run on the full set; save as `evals/baseline.md` with the metrics table and run config.
- [ ] Run it a second time and compare; note how much the numbers vary (even at temperature 0).
- [ ] Compare to the targets in `SPEC.md`; note which are met and which aren't.
- [ ] Read the 5 worst failures and write a one-line guess for each cause.

### 5. Wrap-up (~10 min)

- [ ] Add offline tests for the scoring code using hand-made predictions (known expected metrics).
- [ ] Journal entry.

## Definition of Done

- [ ] `run_eval.py` runs end to end and writes per-example and summary files.
- [ ] `evals/baseline.md` records metrics and exact config.
- [ ] Run-to-run variation noted.
- [ ] Scoring code has offline unit tests.

## Gotchas

- With ~40 examples, one example is 2.5 points. Don't chase tiny differences.
- Don't skip failed calls when computing accuracy; that hides your worst cases.

Next: [Day 26: Iterate](day26.md)

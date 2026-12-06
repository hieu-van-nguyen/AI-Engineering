# Day 24: Dataset for Evals

[Roadmap](../../README.md) · Previous: [Day 23](day23.md) · Next: [Day 25](day25.md)

**Focus:** Dataset for evals
**Time box:** ~1.5–2 hrs
**Deliverable:** `eval_set.jsonl`

## Goal

Hand-label 30–50 realistic examples (inputs plus expected outputs) that become the fixed yardstick for every change you make from now on.

## Notes before you start

- The quality of your labels caps the quality of your evals. Go slowly and be consistent.
- Synthetic data only. If you use an LLM to draft tickets, you must still label them yourself.
- Label **before** looking at model outputs, so the model doesn't bias you.

## Checklist

### 1. Labeling guide (~20 min)

- [ ] Create `m1-foundations/project1/LABELING.md` defining each category and priority level with 2 examples each.
- [ ] Write tie-break rules (e.g., "billing issue that blocks login → `account`") and what counts as `needs_human`.
- [ ] Decide the ground-truth format per field (exact label for categories; for `summary`, no exact match, score later).

### 2. Create the inputs (~35 min)

- [ ] Write or draft 40 synthetic tickets in `m1-foundations/project1/data/raw_tickets.jsonl` (`id`, `subject`, `body`).
- [ ] Cover a spread: all categories with realistic imbalance, but at least 4 of each; all priorities.
- [ ] Include hard cases (at least 8): vague tickets, two issues in one ticket, sarcasm, very short, very long, typos, non-English, and 2 injection attempts.
- [ ] Don't reuse the Day 23 samples as-is; they were seen during prompt writing. Keep them in a separate `dev_samples` set.

### 3. Label them (~40 min)

- [ ] For each ticket, write the expected `category`, `priority`, and `needs_human` in `eval_set.jsonl` (one JSON object per line: `id`, `input`, `expected`).
- [ ] Add a `tags` field for hard cases (e.g., `"injection"`, `"vague"`, `"multi_issue"`) so you can slice results later.
- [ ] Add a short `notes` field where you were unsure.

### 4. Validate the dataset (~20 min)

- [ ] Write `validate_dataset.py` that checks: valid JSON per line, unique IDs, labels within the allowed enums, no empty inputs.
- [ ] Print the label distribution per category and priority, and count of tagged hard cases.
- [ ] Run a second labeling pass on 10 random examples a few hours later (or the next day) without looking at your first labels; compute your own agreement rate. Note disagreements in `LABELING.md` and fix the rules.

### 5. Wrap-up (~5 min)

- [ ] Freeze v1: copy to `eval_set_v1.jsonl` (don't edit it afterward; make v2 if you change labels).
- [ ] Journal entry.

## Definition of Done

- [ ] `eval_set.jsonl` has 30–50 labeled examples, with at least 8 hard cases tagged.
- [ ] `LABELING.md` defines labels and tie-break rules.
- [ ] Validation script passes and prints the label distribution.
- [ ] Self-agreement checked on at least 10 examples.

## Gotchas

- Don't use model outputs as labels without reviewing every one; you'd be measuring the model against itself.
- A heavily imbalanced set makes accuracy misleading. Note it now; Day 25 adds per-class metrics.

Next: [Day 25: Eval harness v1](day25.md)

# Day 26: Iterate

[Roadmap](../../README.md) · Previous: [Day 25](day25.md) · Next: [Day 27](day27.md)

**Focus:** Iterate
**Time box:** ~1.5–2 hrs
**Deliverable:** table of 3+ experiments with scores

## Goal

Improve the pipeline by changing one thing at a time and measuring each change against the baseline.

## Rules

- Change **one thing per experiment**, then run the full eval and record the result.
- Keep the eval set frozen. Don't add or relabel examples mid-experiment.
- Keep a hold-out: set aside 10 examples you do not look at while iterating, and run them once at the end to check you didn't overfit.

## Checklist

### 1. Prepare (~15 min)

- [ ] Split `eval_set_v1.jsonl` into `dev` (about 30) and `holdout` (about 10) files, stratified so hard cases appear in both.
- [ ] Re-run the baseline on `dev` and record it as experiment 0.
- [ ] Create `evals/experiments.md` with columns: ID · Change · Hypothesis · Dev score · Δ vs baseline · Cost/ticket · Latency · Decision.

### 2. Analyze failures (~20 min)

- [ ] Group the baseline's failures into 3–4 categories (e.g., priority too low, multi-issue tickets, injection followed, vague → confident).
- [ ] Rank by how much they cost you under the `SPEC.md` priorities.
- [ ] Write a hypothesis for the top two.

### 3. Run 3+ experiments (~50 min)

Pick from, or add to, this list. One change each:

- [ ] E1: clearer category and priority definitions (with tie-break rules from `LABELING.md`) in prompt `v2`.
- [ ] E2: add 3–5 few-shot examples (not taken from the eval set) in `v3`.
- [ ] E3: add an explicit "reason first, then label" field to the schema (compare accuracy vs cost and latency).
- [ ] E4 (optional): a smaller/cheaper model with the best prompt, or a stricter `needs_human` rule.
- [ ] After each run, record the score, the per-slice change (hard cases vs normal), and keep or revert.
- [ ] Commit each prompt version as a new file (`v2.j2`, `v3.j2`); never edit old versions.

### 4. Confirm and decide (~20 min)

- [ ] Pick the best configuration.
- [ ] Run it **once** on the hold-out set; compare to baseline hold-out. If dev improved but hold-out didn't, note it as overfitting.
- [ ] Update `evals/baseline.md` or create `evals/best.md` with the new config and metrics.
- [ ] Set the default prompt version used by the pipeline.

### 5. Wrap-up (~10 min)

- [ ] Write 3 takeaways in `evals/experiments.md`: what helped, what didn't, what you'd test next.
- [ ] Journal entry.

## Definition of Done

- [ ] `evals/experiments.md` has at least 3 experiments (plus baseline) with scores and decisions.
- [ ] Each experiment changed one thing and has a saved run file.
- [ ] Best config chosen and checked on the hold-out set.
- [ ] Prompt versions are saved as separate files.

## Gotchas

- Beware of fixing individual failures with hyper-specific instructions; they rarely generalize.
- Small improvements (1–2 examples) are noise. State this honestly in the table.

Next: [Day 27: API wrapper](day27.md)

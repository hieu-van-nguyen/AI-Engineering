# Day 29: README + Demo

[Roadmap](../../README.md) · Previous: [Day 28](../day22_day28/day28.md) · Next: [Day 30](day30.md)

**Focus:** README + demo
**Time box:** ~1.5–2 hrs
**Deliverable:** project README with results table

## Goal

Document Project 1 so a stranger can understand, run, and trust it, and record a short demo that shows it working.

## Notes before you start

- Use synthetic data only in the demo. Check the screen for keys, tokens, emails, and internal URLs before recording.
- Record prices and model names with the date; don't hardcode them as permanent facts.

## Checklist

### 1. Gather facts (~15 min)

- [ ] Collect the numbers: baseline and best scores (`evals/baseline.md`, `evals/best.md`), hold-out score, latency, cost per 1,000 tickets, CI runtime.
- [ ] Re-run the best configuration once so the README numbers match a saved run file.
- [ ] List what is known to be weak (from your failure analysis on Day 26).

### 2. Write the project README (~45 min)

In `m1-foundations/project1/README.md`:

- [ ] Problem and users (2–3 sentences).
- [ ] Architecture: a small diagram or ASCII flow (ticket → prompt → model → validation/retry → typed result → API).
- [ ] Quickstart: setup, `.env.example`, run locally, run with Docker, example `curl` call and response.
- [ ] How to run tests and the eval (offline tests vs the real-model eval).
- [ ] **Results table:** baseline vs each experiment vs best, with dev and hold-out scores, per-slice (hard cases), latency, and cost.
- [ ] Limitations and failure modes, honestly stated (small eval set, synthetic data, noise of ±1 example).
- [ ] Safety notes: prompt injection handling, no sensitive data logged, key handling.
- [ ] What you'd do next (3 bullets).

### 3. Record the demo (~30 min)

- [ ] Write a 2-minute script: the problem, one normal ticket, one hard ticket, one injection ticket, the eval table, the CI run.
- [ ] Record the screen (QuickTime, OBS, or your company-approved tool), keeping to about 2 minutes.
- [ ] Review the recording for secrets or private data; re-record if needed.
- [ ] Store the video in an approved location and link it from the README (don't commit large binaries to Git).

### 4. Verify from scratch (~20 min)

- [ ] Clone the repo into a fresh folder and follow your own Quickstart exactly. Fix anything unclear.
- [ ] Check every link in the README resolves.
- [ ] Run a spell check or read it aloud once.

### 5. Wrap-up (~10 min)

- [ ] Journal entry: how long it took, what the demo made you notice about the product.

## Definition of Done

- [ ] Project README has quickstart, architecture, results table, and limitations.
- [ ] A 2-minute demo exists and is linked.
- [ ] A fresh-clone run of the quickstart succeeds.
- [ ] No secrets or private data in the README, recording, or repo.

## Gotchas

- Report the numbers you measured, including bad ones. A results table with only the best run is misleading.
- Don't link to files you haven't committed.

Next: [Day 30: Milestone 1](day30.md)

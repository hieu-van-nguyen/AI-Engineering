# Day 83: Eval tooling

[Roadmap](../../README.md) · Previous: [Day 82](day82.md) · Next: [Day 84](day84.md)

**Focus:** Eval tooling
**Time box:** ~1.5–2 hrs
**Deliverable:** automated eval run producing a report

## Goal

Use an eval framework to produce repeatable reports instead of ad hoc scripts.

## Checklist

### Choose a tool (~20 min)

- [ ] Review Ragas, DeepEval, and promptfoo docs (search current versions); choose one and write why in `notes/eval-tooling.md`.
- [ ] Check that its dependencies and any telemetry settings are acceptable for your company.

### Integrate (~55 min)

- [ ] Install the tool and configure it to call your approved model gateway.
- [ ] Convert `rag_eval.jsonl` into the tool's format; configure metrics for context recall/precision, faithfulness, and answer relevance.
- [ ] Run on the full eval set; save the report (HTML/JSON) under `m3-rag/evals/reports/`.

### Validate the tool (~35 min)

- [ ] Compare the tool's faithfulness scores on your 20 human-labeled answers against your labels; note differences from your own judge.
- [ ] Record cost and runtime of a full run.
- [ ] Add a `make eval` (or script) command to run everything.

## Definition of Done

- [ ] Automated eval run produces a saved report with retrieval and generation metrics.
- [ ] Tool scores compared to human labels; cost and runtime recorded.

## Gotchas

- Do not trust default metric prompts without checking them against your labels.

Next: [Day 84: Hallucination control](day84.md)

# Day 54: Pretraining & alignment

[Roadmap](../../README.md) · Previous: [Day 53](day53.md) · Next: [Day 55](day55.md)

**Focus:** Pretraining & alignment
**Time box:** ~1.5–2 hrs
**Deliverable:** `notes/how-llms-are-trained.md`

## Goal

Understand at a conceptual level how a raw language model becomes a helpful assistant.

## Checklist

### Read (~50 min)

- [ ] Read about pretraining, supervised fine-tuning (SFT), reward modeling, RLHF, and direct preference optimization (DPO), for example in the Hugging Face *LLM Course*, Chip Huyen's *AI Engineering*, or the InstructGPT paper abstract and figures (search for them).

### Write `notes/how-llms-are-trained.md` (~50 min)

- [ ] Draw the pipeline: data → pretraining → SFT → preference tuning → evaluation → deployment.
- [ ] For each stage state: the data used, the objective, the cost scale, and what behavior changes.
- [ ] Explain a preference pair and how DPO uses it without a separate reward model.
- [ ] List three failure modes caused by training (sycophancy, hallucination, refusals) and one mitigation each.
- [ ] Explain what a base model versus an instruct model means in practice for prompting.

### Practice (~15 min)

- [ ] Take a base-style model and an instruct-style model (small, allowed models) and give both the same prompt; record how they differ.

## Definition of Done

- [ ] `notes/how-llms-are-trained.md` has the pipeline diagram and the per-stage table.
- [ ] Base vs instruct comparison recorded.

## Gotchas

- Keep this conceptual; do not try to reproduce RLHF this week.

Next: [Day 55: Fine-tune a classifier](day55.md)

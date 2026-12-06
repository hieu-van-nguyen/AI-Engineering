# Day 56: PEFT/LoRA

[Roadmap](../../README.md) · Previous: [Day 55](day55.md) · Next: [Day 57](../day57_day63/day57.md)

**Focus:** PEFT/LoRA
**Time box:** ~2 hrs
**Deliverable:** LoRA fine-tune of a small open model on a toy instruction set

## Goal

Understand parameter-efficient fine-tuning and run a small LoRA fine-tune.

## Checklist

### Concepts (~35 min)

- [ ] Read the `peft` documentation overview and a LoRA explainer; in `notes/lora.md` explain low-rank adapters (`W + BA`), rank, alpha, target modules, and why QLoRA quantizes the base model.
- [ ] Estimate trainable parameters for rank 8 on a given layer and the percentage of the whole model.

### Setup (~25 min)

- [ ] `uv add peft trl accelerate` (and `bitsandbytes` only if your hardware supports it).
- [ ] Choose a small open-weight model approved by your company (check its license on the model card) that fits your hardware; if you have no suitable hardware, use a hosted notebook environment your company approves.

### Run (~45 min)

- [ ] Write a toy instruction dataset of 100–300 synthetic examples (for example, rewrite text in a fixed style or convert notes to a fixed JSON format); hold out 20.
- [ ] Fine-tune with LoRA for a few epochs; log training and validation loss.
- [ ] Compare outputs on the held-out prompts: base model vs adapter, side by side in a table.
- [ ] Save the adapter and reload it on top of the base model; check outputs are identical.

## Definition of Done

- [ ] LoRA adapter trained on the toy set with logs.
- [ ] Before/after outputs for held-out prompts in a table.
- [ ] Adapter size and trainable-parameter percentage recorded.

## Gotchas

- Never put confidential data in a fine-tuning set; synthetic data only here.
- A toy set can teach format but not knowledge; do not expect it to add facts.

Next: [Day 57: Local inference](../day57_day63/day57.md)

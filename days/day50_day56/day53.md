# Day 53: Model families

[Roadmap](../../README.md) · Previous: [Day 52](day52.md) · Next: [Day 54](day54.md)

**Focus:** Model families
**Time box:** ~1.5–2 hrs
**Deliverable:** comparison table in notes

## Goal

Understand the major model families and how scale and context length shape their behavior.

## Checklist

### Read (~40 min)

- [ ] Read the relevant parts of the Hugging Face *LLM Course* on transformer architectures and a survey or blog on scaling laws (search current sources).
- [ ] In `notes/model-families.md`, explain encoder-only (BERT-style), decoder-only (GPT-style), and encoder-decoder (T5-style): attention masking, typical tasks, and training objective.

### Comparison table (~40 min)

- [ ] Build a table with at least 6 models from allowed families (for example BERT/DistilBERT, T5/Flan-T5, GPT-2, a Llama-class or Mistral-class model, and a hosted frontier model) covering: type, parameter count, context length, training objective, license, typical use, and rough hardware to run.
- [ ] Cite the model card for each row by name, and note the date you checked.

### Concepts (~25 min)

- [ ] Write short answers: what scaling laws say about compute, data, and parameters; why context length is costly; what an emergent ability claim means and why to be skeptical.
- [ ] Estimate memory for a 7B-parameter model at 16-bit and 4-bit precision for weights only.

## Definition of Done

- [ ] Comparison table with at least 6 models and dated sources.
- [ ] Notes answering the concept questions, including the memory estimate.

## Gotchas

- Model sizes, context lengths, and licenses change fast; always record the date and check the current model card.

Next: [Day 54: Pretraining & alignment](day54.md)

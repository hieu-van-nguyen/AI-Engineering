# Day 11: Prompting Basics

[Roadmap](../../README.md) · Previous: [Day 10](day10.md) · Next: [Day 12](day12.md)

**Focus:** Prompting basics
**Time box:** ~1.5–2 hrs
**Deliverable:** 5 prompt variants for one task with results table

## Goal

Learn to write clear prompts and measure which variant is better, instead of guessing.

## Checklist

### 1. Read (~25 min)

- [ ] Read the Anthropic *Prompt Engineering* guide sections on being clear and direct, using examples (multishot), and structuring with XML tags/delimiters. Skim the OpenAI prompting guide for comparison.
- [ ] Write a 5-bullet checklist of prompt techniques in `notes/prompting.md`.

### 2. Pick the task and a mini dataset (~20 min)

- [ ] Choose ONE task you can score, e.g., classify support tickets into 4 categories, extract a due date from text, or rewrite text to a given tone.
- [ ] Create 12–15 test inputs with expected outputs in `m1-foundations/day11/dataset.jsonl`. Include 2–3 tricky edge cases.

### 3. Write 5 prompt variants (~35 min)

Save each as a text file under `m1-foundations/day11/prompts/`:

- [ ] V1: Bare instruction (one sentence).
- [ ] V2: Instruction with a role and explicit rules.
- [ ] V3: V2 plus delimiters around input (e.g., `<ticket>...</ticket>`).
- [ ] V4: V3 plus an exact output format (e.g., one label only, or a JSON shape).
- [ ] V5: V4 plus 3 few-shot examples (not drawn from your test set).

### 4. Run and score (~30 min)

- [ ] Write `run_variants.py`: for each variant and each input, call your model of choice (temperature 0, small `max_tokens`) and compare to the expected answer.
- [ ] Reuse your retry-free simple client for now (the robust wrapper comes on Day 13).
- [ ] Record accuracy per variant, average output length, and any parsing failures in a results table (`results.md`).
- [ ] Examine the 3 worst failures and note why they happened.

### 5. Wrap-up (~10 min)

- [ ] Write 3 conclusions: which technique helped most, which didn't, and what you'd try next.
- [ ] Journal entry.

## Definition of Done

- [ ] 5 prompt variants saved as files.
- [ ] Results table with accuracy per variant on 12+ examples.
- [ ] Written conclusions about what helped.
- [ ] Dataset and prompts are committed; no secrets or sensitive data.

## Gotchas

- With 12–15 examples, a 1-example difference is noise. Say so in your conclusions.
- Keep few-shot examples out of the test set to avoid leakage.

Next: [Day 12: Reasoning prompts](day12.md)

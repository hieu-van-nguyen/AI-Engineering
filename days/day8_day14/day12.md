# Day 12: Reasoning Prompts

[Roadmap](../../README.md) · Previous: [Day 11](day11.md) · Next: [Day 13](day13.md)

**Focus:** Reasoning prompts
**Time box:** ~1.5–2 hrs
**Deliverable:** A/B on 10 reasoning questions, written findings

## Goal

Learn when asking a model to reason step by step improves answers, and what it costs in tokens and latency.

## Checklist

### 1. Read (~25 min)

- [ ] Read the Anthropic guidance on letting the model think (chain-of-thought) and the docs on extended thinking / reasoning models (check current docs for exact parameters).
- [ ] Skim the original chain-of-thought paper abstract and note in 3 sentences what it claims.
- [ ] Add a short section "When CoT helps / hurts" to `notes/prompting.md` (math, multi-step logic, planning vs simple lookups, classification, latency-sensitive tasks).

### 2. Build the question set (~25 min)

- [ ] Create `m1-foundations/day12/questions.jsonl` with 10 questions and verified answers:
  - [ ] 4 multi-step arithmetic or word problems
  - [ ] 3 logic/ordering puzzles
  - [ ] 2 simple factual questions (control group)
  - [ ] 1 trick question that invites a quick wrong answer
- [ ] Double-check each expected answer yourself. Bad ground truth ruins the test.

### 3. Define the prompt conditions (~15 min)

- [ ] A: "Answer with only the final answer."
- [ ] B: "Think step by step, then give the final answer on a last line starting with `ANSWER:`."
- [ ] C (optional): use the provider's extended thinking / reasoning setting if available for your model, with a small thinking budget.
- [ ] Make the final answer easy to parse (`ANSWER:` line) so scoring is automatic.

### 4. Run and score (~35 min)

- [ ] Write `run_cot_ab.py`: run each question under each condition at temperature 0 (or the provider's default for reasoning mode), 1 run each.
- [ ] If budget allows, run each question 3 times and use majority vote or average accuracy.
- [ ] Record: correctness, output tokens, latency per condition.
- [ ] Build a results table: accuracy, mean output tokens, mean latency for A vs B (vs C).

### 5. Analyze (~15 min)

- [ ] Write findings in `m1-foundations/day12/findings.md`:
  - [ ] Did step-by-step help? On which question types?
  - [ ] What did it cost in tokens and seconds?
  - [ ] Any case where reasoning made the answer worse or no better?
  - [ ] Your rule of thumb for when to use each.
- [ ] Journal entry.

## Definition of Done

- [ ] 10 verified questions and a working A/B script.
- [ ] Results table with accuracy, tokens, and latency per condition.
- [ ] Written findings with a rule of thumb.

## Gotchas

- 10 questions is a small sample; state the uncertainty.
- Don't rely on reading the model's reasoning text as ground truth for why it answered; it can be inconsistent with the answer.

Next: [Day 13: Streaming & errors](day13.md)

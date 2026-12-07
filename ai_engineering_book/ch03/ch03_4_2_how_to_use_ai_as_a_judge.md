# 3.4.2 How to Use AI as a Judge

[Book index](../../ai_engineering_book.md) · [AI as a judge](ch03_4_ai_as_a_judge.md) · Previous: [Why AI as a Judge?](ch03_4_1_why_ai_as_a_judge.md) · Next: [Limitations of AI as a Judge](ch03_4_3_limitations_of_ai_as_a_judge.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Learn how to design, run, and validate a model-based judge.

## Three common judging setups

| Setup | What the judge sees | Output | Typical use |
|-------|---------------------|--------|-------------|
| **Single response, no reference** | Input and one output | A score or label against a rubric | Tone, helpfulness, safety, format |
| **Single response with reference** | Input, output, and a reference answer | Whether the output agrees with the reference | Correctness for open phrasing |
| **Pairwise comparison** | Input and two outputs | Which is better (or a tie) | Comparing prompts, models, or versions |

## Anatomy of a judge prompt

1. **Task description:** what the judge is evaluating and the context.
2. **Criteria:** exactly what "good" means for this evaluation. One criterion per prompt is easier to calibrate.
3. **Scoring system:** a small scale with defined levels, or categories. Clear labels work better than wide numeric ranges.
4. **Examples:** a few scored examples, including borderline ones.
5. **Output format:** structured output (for example JSON) with a short reason and the score, so results can be parsed.
6. **The material to judge:** input, output, and any reference or source documents, clearly delimited.

### Example judge prompt (template)

```text
You are evaluating a customer-support answer.

Criterion: Faithfulness. The answer must only state facts supported by the provided context.

Scale:
1 = Contains claims contradicted by or absent from the context.
2 = Mostly supported, with one minor unsupported detail.
3 = Fully supported by the context.

Context:
<context>
{context}
</context>

Question:
<question>{question}</question>

Answer to evaluate:
<answer>{answer}</answer>

Respond with JSON: {"reason": "<one or two sentences>", "score": <1|2|3>}
```

Keep the template versioned and reuse it exactly across runs.

## Design guidelines

- **Be specific.** Vague criteria ("is it good?") produce unstable scores.
- **Use a small, well-defined scale** (for example 3 to 5 levels or pass/fail).
- **Ask for the reason before the score** if you want the judge to reason first; verify whether this helps on your task.
- **Separate criteria** into separate judge calls instead of one blended score.
- **Use low-variance settings** (low temperature) and run more than once when stakes are high.
- **For pairwise judging, randomize order** and ideally run both orders to cancel position bias.
- **Provide source material** for faithfulness checks rather than relying on the judge's own knowledge.

## Validate the judge

A judge is a measurement tool, so test it:

1. Collect a **human-labeled sample** (for example a few dozen cases covering easy and hard ones).
2. Compare judge scores with human labels: agreement rate, disagreements, and error patterns.
3. Revise the prompt, scale, or examples and re-check.
4. Measure **self-consistency:** run the same cases several times and see how often the score changes.
5. Re-validate whenever you change the judge model, prompt, or the task.

Report agreement together with scores, so readers know how much to trust them.

## Operational tips

- **Version everything:** judge model identifier, prompt, rubric, and settings, and store them with each result.
- **Cache** judgments for identical inputs to save cost.
- **Sample and spot-check** judge results with humans regularly.
- **Control cost and latency:** long contexts and strong judges are expensive; run on samples or use cheaper judges after validation.
- **Handle parse failures:** validate the judge's output format and retry.

## Takeaways

- Pick a setup (single, referenced, pairwise), write a precise rubric with a small scale, and demand structured output.
- Validate against human labels and measure consistency before trusting scores.
- Version prompts and judge models; spot-check continuously.

## Self-check questions

1. List the six parts of a good judge prompt.
2. Why randomize answer order in pairwise judging?
3. How would you check that a judge is reliable for your task?

## Hands-on tie-in with this roadmap

- [Day 82: Generation eval](../../days/day78_day84/day82.md): write judge prompts and calibrate them against 20 human labels.
- [Day 130: Online evaluation](../../days/day127_day133/day130.md): schedule judge scoring over sampled traces.

Next: [Limitations of AI as a Judge](ch03_4_3_limitations_of_ai_as_a_judge.md)

# 4.3.1 Step 1. Evaluate All Components in a System

[Book index](../../ai_engineering_book.md) · [Evaluation pipeline](ch04_3_design_your_evaluation_pipeline.md) · Previous: [Design Your Evaluation Pipeline](ch04_3_design_your_evaluation_pipeline.md) · Next: [Step 2. Create an Evaluation Guideline](ch04_3_2_step_2_create_an_evaluation_guideline.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Treat the application as a system of parts and evaluate each part as well as the whole, so you can find where problems come from.

## Why not only evaluate end to end

Real applications are rarely one model call. They combine retrieval, prompt assembly, one or more model calls, tools, parsers, guardrails, and memory. A bad final answer can come from any of these. If you only measure the final output, you know *that* something is wrong but not *where*.

## Two levels of evaluation

| Level | Question | Use |
|-------|----------|-----|
| **End-to-end** | Does the system achieve the user's goal? | Overall quality, business impact, release decisions |
| **Component-level** | Does each part do its job? | Diagnosis, targeted improvement, cheaper and faster tests |

You need both. End-to-end metrics tell you whether to worry; component metrics tell you what to fix.

## Map the system

1. **Draw the pipeline:** inputs, each step, and outputs.
2. **List what could go wrong at each step.**
3. **Choose a metric per step,** and a metric for the whole.
4. **Log intermediate results (traces)** so you can inspect each step for any request.

### Example components and metrics

| Component | What can fail | Example metric |
|-----------|---------------|----------------|
| Input handling or parsing | Garbled text, wrong language detection | Parse accuracy, error rate |
| Retrieval | Missing or irrelevant documents | recall@k, MRR, nDCG |
| Prompt assembly | Truncated context, missing fields | Format and completeness checks |
| Model generation | Hallucination, ignores instructions | Faithfulness, instruction compliance |
| Tool calls | Wrong tool, wrong arguments | Tool-selection and argument accuracy |
| Output parsing and validation | Invalid schema | Schema-validity rate |
| Guardrails and safety filters | Blocking good content, missing bad content | Precision and recall of the filter |
| Memory and context management | Forgetting or mixing users | Recall of stored facts, leakage tests |
| Whole system | Task not completed | Task success rate, user satisfaction |

## Worked example: a document-to-record pipeline

Suppose a system extracts a structured record from uploaded files: step A converts a file to text, step B extracts fields with a model.

- If you only check the final fields and accuracy is low, you cannot tell whether the file conversion lost text or the model misread it.
- Evaluate A (text conversion quality) and B (extraction accuracy given **correct** text) separately, then the combined result.
- You may find A causes most errors, and no prompt change would have helped.

## Conversational and multi-step systems

- **Per-turn evaluation:** is each reply good given the conversation so far?
- **Per-task or per-conversation evaluation:** did the user reach their goal, and how many turns did it take?
- For **agents**, evaluate the **trajectory** (tool choices, order, wasted steps) and the final result.

## Tips

- Start with **simple, cheap component checks**; they run faster and point to causes.
- Make **fixtures** for components: fixed inputs for retrieval, fixed retrieved context for generation, so you test each in isolation.
- Keep **traces** for production requests; failed cases become new test cases.
- Attribute errors: for each failure, mark which component caused it, and count by component to prioritize work.

## Takeaways

- Evaluate both the whole and the parts; component metrics enable diagnosis.
- Draw the pipeline, list failure modes, assign a metric per component, and log traces.
- Use failure attribution to decide what to improve next.

## Self-check questions

1. Why is end-to-end evaluation alone insufficient?
2. Choose a system you know, list its components, and give one metric for each.
3. How does a trace help with evaluation?

## Hands-on tie-in with this roadmap

- [Day 77: Retrieval metrics](../../days/day71_day77/day77.md): recall@k, MRR, nDCG for the retriever.
- [Day 82: Generation eval](../../days/day78_day84/day82.md): evaluate generation separately from retrieval.
- [Day 105: Agent evals](../../days/day99_day105/day105.md): task success and trajectory correctness.
- [Day 107: Failure analysis](../../days/day106_day112/day107.md): categorize failing traces by cause.

Next: [Step 2. Create an Evaluation Guideline](ch04_3_2_step_2_create_an_evaluation_guideline.md)

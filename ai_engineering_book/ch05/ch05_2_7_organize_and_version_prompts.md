# 5.2.7 Organize and Version Prompts

[Book index](../../ai_engineering_book.md) · [Best practices](ch05_2_prompt_engineering_best_practices.md) · Previous: [Evaluate Prompt Engineering Tools](ch05_2_6_evaluate_prompt_engineering_tools.md) · Next: [Defensive Prompt Engineering](ch05_3_defensive_prompt_engineering.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Manage prompts as proper engineering artifacts so changes are visible, testable, and reversible.

## Why it matters

Prompts determine application behavior as much as code does. A one-word change can alter results. If prompts are scattered through the codebase as inline strings, nobody can tell which version produced which behavior, regressions are hard to trace, and non-engineers cannot review them. Treat prompts like code and configuration.

## Organize

### Separate prompts from application logic
Store prompts in their own files (for example a `prompts/` directory) instead of long strings inside functions. This makes them easy to read, diff, review, and edit.

### Use templates with named parameters
```text
You are a support analyst. Summarize the ticket for {audience}.
Limit: {max_words} words.

<ticket>
{ticket_text}
</ticket>
```
Fill parameters in code. Validate that all placeholders are provided, and avoid building prompts by hand-concatenating strings in many places.

### Give each prompt an identity and metadata
Record: a stable name, purpose, owner, version, target model(s), required inputs, output format, and the evaluation set and scores it was validated on.

### Keep prompts modular
Reuse shared pieces (safety rules, style guide, output schema) as components that several prompts include, so a policy change happens in one place.

### Keep related items together
Store each prompt with its **examples, test cases, and expected outputs**, so tests travel with the prompt.

## Version

### Use version control
Keep prompts in Git with meaningful commit messages. Reviews and diffs apply to prompts exactly as they do to code.

### Version explicitly
Give prompts version identifiers (semantic versions or dated names). Log the **prompt version, model identifier, and parameters** with every production request and evaluation result, so you can reproduce and compare.

### Decouple prompt releases from code releases when needed
Options include:

- **Prompts in the code repository** (simplest, strongest review and CI).
- **A separate prompt repository or registry** with its own release cycle, useful when many services share prompts or non-engineers edit them.
- **A prompt management platform** that stores versions and serves them at runtime (weigh against [tool risks](ch05_2_6_evaluate_prompt_engineering_tools.md)).

### Control changes
- Require review for prompt changes that affect production.
- Run the **evaluation suite on every prompt change** and block regressions (see [Step 3](../ch04/ch04_3_3_step_3_define_evaluation_methods_and_data.md)).
- Roll out gradually (a small percentage of traffic first) for high-impact changes, and keep the ability to **roll back** quickly.
- Pin **model versions** where possible, and re-run evaluations when the model changes.

## Document

- Note **why** a prompt looks the way it does: failures it addresses, constraints from policy, and experiments that failed.
- Keep a changelog.
- Avoid putting **secrets** in prompt files; load credentials separately.

## A minimal layout

```text
prompts/
  triage/
    v1.txt
    v2.txt
    meta.yaml      # owner, model, inputs, eval scores
    examples.jsonl
    tests/
  shared/
    safety_rules.txt
    output_schema.json
```

## Takeaways

- Store prompts as files with templates, metadata, and tests, not as inline strings.
- Version them in Git, log versions in production, and gate changes with evaluations.
- Support quick rollback and avoid secrets in prompts.

## Self-check questions

1. Why log the prompt version with every request?
2. Give two reasons to keep prompts out of function bodies.
3. What should happen automatically when a prompt changes?

## Hands-on tie-in with this roadmap

- [Day 19: Prompt management](../../days/day15_day21/day19.md): a `prompts/` directory with versions and a loader.
- [Day 131: Regression testing](../../days/day127_day133/day131.md): CI gating and a prompt/model change process.

Next: [Defensive Prompt Engineering](ch05_3_defensive_prompt_engineering.md)

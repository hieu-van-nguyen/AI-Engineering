# 1.2.1 Coding

[Book index](../../ai_engineering_book.md) · [Use cases overview](ch01_5_foundation_model_use_cases.md) · Next: [Image and Video Production](ch01_5_2_image_and_video_production.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## What it is

Using foundation models to read, write, explain, and change source code. Coding is one of the most widely adopted use cases because developers are early adopters, the output can be checked mechanically, and the demand for faster delivery is constant.

## Typical tasks

- **Autocomplete and generation:** finish a line, write a function from a comment or a spec.
- **Explanation:** describe what unfamiliar code does, summarize a pull request.
- **Test generation:** propose unit tests and edge cases.
- **Debugging:** explain an error message, propose a fix, trace a failing test.
- **Refactoring and migration:** rename, restructure, port between languages or framework versions.
- **Documentation:** docstrings, README sections, API docs.
- **Higher-level assistance:** agents that read a repository, plan changes, edit several files, and run tests.

## Why foundation models fit

- Code is text with strict structure and lots of public examples, so models trained on large corpora handle it well.
- The task often has a **verifiable result**: code compiles, tests pass, linters are clean.
- Context is local (the open file, nearby files), so useful prompts are easy to assemble.

## Challenges and risks

- **Plausible but wrong code.** Output can look right, compile, and still be subtly incorrect or insecure.
- **Outdated or invented APIs.** Models may call functions or options that do not exist or have changed.
- **Context limits.** Large codebases do not fit in a prompt; retrieving the right files is a design problem.
- **Security and licensing.** Generated code may include vulnerabilities, and sending proprietary code to an external service may violate policy.
- **Over-reliance.** Accepting code without understanding it creates maintenance debt.

## Evaluation angle

Coding allows **functional correctness** evaluation: run the code against tests. Common checks are pass rates on unit tests, build success, lint cleanliness, and for edit tasks whether the change resolves the issue without breaking other tests. You also care about latency (autocomplete must feel instant) and acceptance rate of suggestions.

## Builder tips

- Give the model the right context: the function signature, related types, conventions, and failing test output.
- Close the loop with tools: run tests and feed errors back for another attempt.
- Keep a human review step, and apply the same standards as for human-written code.
- Check your organization's rules before sending any code to an external provider.

## Takeaways

- Coding is a strong first use case because outputs are testable.
- Success depends on context selection and a feedback loop with real tools, not on the model alone.

## Self-check questions

1. Why is functional correctness a practical metric for code but not for essays?
2. Name two risks of accepting generated code without review.
3. How would you give an assistant enough context about a large repository?

## Hands-on tie-in with this roadmap

- [Day 103: Code & computer tools](../../days/day99_day105/day103.md): sandboxed code execution and file tools for agents.
- [Day 177: Coding interview prep](../../days/day176_day180/day177.md): LLM-flavored coding tasks.

Next: [Image and Video Production](ch01_5_2_image_and_video_production.md)

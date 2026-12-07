# 5.4 Summary

[Book index](../../ai_engineering_book.md) · Previous: [Defenses Against Prompt Attacks](ch05_3_4_defenses_against_prompt_attacks.md) · Next: [Chapter 6: RAG](../ch06/ch06_1_rag.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Chapter 5 in one paragraph

Prompt engineering adapts a model by changing its input: a structured prompt with task, constraints, examples, context, and input; zero-shot or few-shot in-context learning; system prompts for standing rules and user prompts for the current request; and a context window used wisely because models use long inputs unevenly. Good practice means clear and explicit instructions, sufficient context, decomposed tasks, room to reason, iteration through measured experiments, careful use of tools, and prompts managed like code. Because models cannot separate instructions from data, applications also need defensive engineering: assume prompts leak, expect jailbreaks and injection, limit what can be extracted, and layer defenses with least privilege.

## Recap by section

| Section | Key ideas |
|---------|-----------|
| [Introduction to Prompting](ch05_1_introduction_to_prompting.md) | Cheapest adaptation lever; model-dependent |
| [Prompt Structure](ch05_1_1_prompt_structure.md) | Task, rules, examples, context, input, output cue; delimiters; stable first |
| [In-Context Learning](ch05_1_2_in_context_learning_zero_shot_and_few_shot.md) | Zero-shot versus few-shot; choose diverse, correct examples |
| [System Prompt and User Prompt](ch05_1_3_system_prompt_and_user_prompt.md) | Standing rules versus current request; priority is not security |
| [Context Length and Context Efficiency](ch05_1_4_context_length_and_context_efficiency.md) | Token budget; uneven use of long context |
| [Prompt Engineering Best Practices](ch05_2_prompt_engineering_best_practices.md) | Seven habits; treat tips as hypotheses |
| [Write Clear and Explicit Instructions](ch05_2_1_write_clear_and_explicit_instructions.md) | Task, audience, format, definitions, fallbacks |
| [Provide Sufficient Context](ch05_2_2_provide_sufficient_context.md) | Ground answers, cite, allow "I don't know" |
| [Break Complex Tasks into Simpler Subtasks](ch05_2_3_break_complex_tasks_into_simpler_subtasks.md) | Chaining, routing; watch error propagation |
| [Give the Model Time to Think](ch05_2_4_give_the_model_time_to_think.md) | Chain-of-thought; parseable answers; measure cost |
| [Iterate on Your Prompts](ch05_2_5_iterate_on_your_prompts.md) | One change at a time; read failures; avoid overfitting |
| [Evaluate Prompt Engineering Tools](ch05_2_6_evaluate_prompt_engineering_tools.md) | Check hidden prompts, cost, portability, data handling |
| [Organize and Version Prompts](ch05_2_7_organize_and_version_prompts.md) | Files, templates, metadata, Git, rollback |
| [Defensive Prompt Engineering](ch05_3_defensive_prompt_engineering.md) | Anticipate misuse; limit privileges |
| [Proprietary Prompts and Reverse Prompt Engineering](ch05_3_1_proprietary_prompts_and_reverse_prompt_engineering.md) | Prompts cannot be reliably secret |
| [Jailbreaking and Prompt Injection](ch05_3_2_jailbreaking_and_prompt_injection.md) | Direct versus indirect; impact scales with privileges |
| [Information Extraction](ch05_3_3_information_extraction.md) | Leaks from context, connected systems, and memorized data |
| [Defenses Against Prompt Attacks](ch05_3_4_defenses_against_prompt_attacks.md) | Layered model, prompt, and system defenses; measure attack success and false refusals |

## Ideas to remember

1. A prompt is more than an instruction: structure it and delimit the parts.
2. Few-shot examples should be diverse, correct, and kept out of your test set.
3. System prompts hold standing rules, but priority is a tendency, not a security boundary.
4. Context is a budget, and models use it unevenly; place and trim deliberately.
5. Be explicit about task, audience, format, definitions, and edge cases.
6. Ground answers in provided context and allow abstention.
7. Split complex tasks into steps and validate between them.
8. Reasoning before answering helps some tasks; measure the cost and keep answers parseable.
9. Iterate with controlled experiments and a held-out set; version prompts like code.
10. Assume prompts leak and models can be manipulated: no secrets in prompts, enforce rules in code, layer defenses, and test continuously.

## What comes next

Chapter 6 covers RAG and agents: retrieval architecture and optimization, and agents that plan and use tools. Both extend prompting by supplying context and capabilities in a structured way, and both inherit the injection risks described here.

## Self-check questions (whole chapter)

1. Write a prompt for a task of your choice that has all six parts and delimits untrusted input.
2. Plan three prompt experiments for it, and say how you would judge improvement.
3. List five defenses you would put around it if it reads emails and can send replies.
4. Explain why putting a credential in its system prompt is a mistake.

## Hands-on tie-in with this roadmap

- [Day 11: Prompting basics](../../days/day8_day14/day11.md) and [Day 12: Reasoning prompts](../../days/day8_day14/day12.md): measured prompt experiments.
- [Day 19: Prompt management](../../days/day15_day21/day19.md) and [Day 131: Regression testing](../../days/day127_day133/day131.md): versioning and gating prompt changes.
- [Day 110: Prompt injection & safety](../../days/day106_day112/day110.md): a red-team set against your own system.

Next: [Chapter 6: RAG](../ch06/ch06_1_rag.md)

# 5.3.1 Proprietary Prompts and Reverse Prompt Engineering

[Book index](../../ai_engineering_book.md) · [Defensive prompt engineering](ch05_3_defensive_prompt_engineering.md) · Previous: [Defensive Prompt Engineering](ch05_3_defensive_prompt_engineering.md) · Next: [Jailbreaking and Prompt Injection](ch05_3_2_jailbreaking_and_prompt_injection.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand why prompts are treated as intellectual property, why they are hard to keep secret, and how to plan accordingly.

## Prompts as valuable assets

A well-tuned prompt, with its examples, rules, and structure, can embody significant effort and domain knowledge. Companies may treat it as proprietary, and some people share or sell prompts. Competitors may want to copy it.

## Reverse prompt engineering

**Reverse prompt engineering** means working out the prompt behind a product by studying its behavior or by getting the application to reveal it. At a conceptual level there are two routes:

- **Inference from outputs.** By observing many responses, someone can guess the instructions, format, and persona behind them.
- **Eliciting the prompt directly.** Users may try to get the model to repeat or describe its hidden instructions. Models are not designed to guard their own context, so success is often possible, even when the prompt says "keep this secret".

The result may not be a word-for-word copy, but it can be close enough to replicate the behavior. Even a partly correct reconstruction helps a competitor or an attacker looking for weaknesses.

## Why secrecy is unreliable

- The system prompt is **part of the text the model sees**, and the model can be induced to reproduce text it sees.
- Instructions to "never reveal" are themselves just more text, and can be worked around.
- Detection is imperfect: filters can catch exact copies but not paraphrases.
- Any behavior visible to users **leaks information** about the prompt.

## What to do instead

1. **Assume your prompt will be seen.** Write it so that disclosure would be embarrassing at worst, not damaging.
2. **Never put secrets in prompts:** API keys, credentials, private URLs, personal data, or confidential business rules whose exposure would cause harm.
3. **Keep valuable logic outside the prompt:** in code, tools, retrieval, and server-side checks that the model cannot reveal. Enforce permissions and policies in code, not by instruction.
4. **Compete on more than the prompt:** data, integration, user experience, evaluation, and iteration speed are harder to copy than text.
5. **Add output filters where leakage matters:** check responses for large overlaps with the system prompt and block or redact them. Treat this as a speed bump, not a guarantee.
6. **Use terms and legal protections** where appropriate (licenses, terms of service), understanding they deter rather than technically prevent copying.
7. **Test your own exposure:** include "does the app reveal its instructions?" in red-team tests and measure how often.

## Ethical and legal notes

Reconstructing someone else's prompt may violate their terms of service or applicable law, depending on context. Use these ideas to protect your own systems and to understand risks, and follow the rules of any system you test. Test only systems you own or are authorized to assess.

## Takeaways

- Prompts have value, but cannot be made reliably secret.
- Design as if the prompt is public: no secrets, logic and enforcement in code.
- Rely on broader advantages (data, product, speed) for defensibility.

## Self-check questions

1. Why is "do not reveal these instructions" an unreliable defense?
2. Name three things that should never appear in a system prompt.
3. Where should valuable business rules live instead?

## Hands-on tie-in with this roadmap

- [Day 110: Prompt injection & safety](../../days/day106_day112/day110.md): include system-prompt exposure in your red-team tests.

Next: [Jailbreaking and Prompt Injection](ch05_3_2_jailbreaking_and_prompt_injection.md)

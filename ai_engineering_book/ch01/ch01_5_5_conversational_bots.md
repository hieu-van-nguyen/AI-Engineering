# 1.2.5 Conversational Bots

[Book index](../../ai_engineering_book.md) · [Use cases overview](ch01_5_foundation_model_use_cases.md) · Previous: [Education](ch01_5_4_education.md) · Next: [Information Aggregation](ch01_5_6_information_aggregation.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## What it is

Applications where the user interacts with a model through natural-language conversation. Chat is the most visible interface of foundation models and also a container for other use cases: a chat window can host coding help, tutoring, search, and task automation.

## Typical tasks and forms

- **General assistants:** answer questions, help with many tasks in one interface.
- **Customer support bots:** answer product questions, check order status, escalate to humans.
- **Product copilots:** an assistant embedded in an application that knows the app's features and the user's data.
- **Voice assistants:** spoken input and output, with extra latency and speech-recognition concerns.
- **Companions and role play:** characters with personas for entertainment, practice, or social interaction.
- **Internal helpdesks:** HR, IT, and policy questions for employees.
- **Interviewing and coaching:** practice conversations, structured intake, or surveys.

## Why foundation models fit

- Models handle free-form language, follow instructions, and keep the thread of a conversation.
- One model can serve many intents without hand-built dialog trees.
- Tone and persona are controlled through a system prompt.

## What makes a good bot

- **Memory.** Models do not remember between calls; the application must supply history, summaries, or stored facts.
- **Grounding.** Use retrieval or tools so answers reflect current, authoritative information.
- **Tools and handoff.** Look up data, take actions, and pass to a human when needed.
- **Tone and persona.** Consistent voice, appropriate for the brand and audience.
- **Boundaries.** Refuse or redirect out-of-scope, unsafe, or sensitive requests.

## Challenges and risks

- **Hallucination** presented confidently to customers.
- **Prompt injection and data leakage** through user messages or retrieved content.
- **Long conversations:** context limits, drifting behavior, and rising cost.
- **Emotional reliance and safety** in companion-style products, especially for vulnerable users.
- **Handling failure gracefully:** admitting uncertainty and escalating.

## Evaluation angle

- **Task success and resolution rate** (did the user's problem get solved?).
- **Containment vs escalation** rates, and quality of handoffs.
- **Conversation-level metrics:** turns to resolution, user satisfaction, thumbs up/down.
- **Safety tests** with adversarial and off-topic inputs.
- Evaluate whole conversations, not just single replies.

## Builder tips

- Start with a narrow scope and a clear fallback to a human.
- Log conversations (respecting privacy) and review failures regularly.
- Budget context: summarize or trim history rather than sending everything.

## Takeaways

- A chat interface is easy to build and hard to make reliable; memory, grounding, and boundaries are the real work.
- Judge bots on outcomes across a whole conversation.

## Self-check questions

1. Why must the application, not the model, manage conversation memory?
2. Name three things a support bot needs beyond a good model.
3. What would a conversation-level evaluation measure that a single-reply evaluation misses?

## Hands-on tie-in with this roadmap

- [Day 86: API + UI](../../days/day85_day91/day86.md): a streaming chat service with a simple UI.
- [Day 95: Context management](../../days/day92_day98/day95.md) and [Day 96: Memory](../../days/day92_day98/day96.md): history budgeting and persistent memory.

Next: [Information Aggregation](ch01_5_6_information_aggregation.md)

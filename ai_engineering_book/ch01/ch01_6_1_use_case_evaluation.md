# 1.3.1 Use Case Evaluation

[Book index](../../ai_engineering_book.md) · [Planning overview](ch01_6_planning_ai_applications.md) · Previous: [Planning AI Applications](ch01_6_planning_ai_applications.md) · Next: [Setting Expectations](ch01_6_2_setting_expectations.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Decide whether an application is worth building, and with what role for the AI and for people. The first question is not "can the model do it?" but "why are we building it?".

## Why build this? Three common motivations

| Motivation | Meaning | Typical stance |
|------------|---------|----------------|
| **Threat** | If competitors adopt AI and you don't, you may lose customers or relevance. | Urgent, defensive; move even without a perfect case. |
| **Opportunity** | AI can raise productivity, reduce cost, or open new revenue. | Strategic; build a business case with expected gains. |
| **Uncertainty** | You are not sure how AI affects your market but don't want to be left behind. | Explore with small, cheap experiments. |

The motivation shapes the risk you accept. A defensive project may start with a thin version; an opportunity project should carry a measurable benefit.

## What role will AI play?

Ask how central the AI is and how it interacts with the user.

- **Critical vs complementary.** If the product cannot work without AI (for example, a face-based unlock), AI is critical and its accuracy bar is high. If AI improves an existing flow (for example, suggested replies), it is complementary and can fail gracefully.
- **Reactive vs proactive.** A reactive feature responds to a user request (chat, search). A proactive one acts on its own (alerts, automatic suggestions). Proactive features can annoy users if wrong, so they need a higher quality bar.
- **Dynamic vs static.** Features that learn or adapt per user over time are different from fixed, shared behavior.

## What role will humans play?

Decide how much people stay involved. A common ladder:

1. **AI suggests, human decides** (draft an email; person sends it).
2. **AI acts on low-risk cases, human handles hard ones** (automate easy tickets; escalate the rest).
3. **AI acts autonomously** with monitoring and audit.

Move up the ladder only when evaluation shows reliable results. This staged approach lets you ship value early and gather real data.

## Defensibility: is it worth building yourself?

- **Low barrier means low moat.** If a competitor can replicate the feature by calling the same API, the feature alone is not a differentiator.
- **Sources of advantage:** proprietary or unique data, distribution (existing users), workflow integration, brand and trust, speed of iteration.
- **Build vs buy:** use an off-the-shelf product when the problem is generic; build when it is core to your differentiation or needs your data and controls.

## Checklist for evaluating a use case

- [ ] A clear user problem and a named user.
- [ ] A reason AI fits (language, variety, scale) rather than simple rules.
- [ ] A defined role for the model and for humans.
- [ ] A cost of failure you can tolerate.
- [ ] Access to the data and systems the app needs, and permission to use them.
- [ ] A way to tell success from failure.
- [ ] A view of what makes this hard for others to copy.

## Takeaways

- Start from the reason for building; the motivation sets the risk tolerance.
- Decide the AI's role (critical or complementary, reactive or proactive) and the human's role explicitly.
- Defensibility comes from data, distribution, and integration more than from the model call.

## Self-check questions

1. Which motivation (threat, opportunity, uncertainty) fits a first small experiment, and why?
2. Why does a proactive feature need a higher quality bar than a reactive one?
3. Give one reason not to build a feature that is easy to copy.

## Hands-on tie-in with this roadmap

- [Day 22: Project design](../../days/day22_day28/day22.md): write the problem, users, and scope in a one-page spec.
- [Day 58: When to fine-tune](../../days/day57_day63/day58.md): a decision framework for prompting vs RAG vs fine-tuning.

Next: [Setting Expectations](ch01_6_2_setting_expectations.md)

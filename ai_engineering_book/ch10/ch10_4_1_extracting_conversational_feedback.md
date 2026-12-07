# 10.4.1 Extracting Conversational Feedback

[Book index](../../ai_engineering_book.md) · [User feedback](ch10_4_user_feedback.md) · Previous: [User Feedback](ch10_4_user_feedback.md) · Next: [Feedback Design](ch10_4_2_feedback_design.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Learn to read feedback signals from the conversation itself, since in chat interfaces users rarely click a rating button but constantly reveal how they feel through what they say and do.

Figures are illustrative arithmetic.

## Why conversations carry feedback

In a conversational product, every next message is a reaction to the previous answer. A user who says "thanks, that works" is satisfied; one who rewrites the question three times is not. These signals are **implicit**, **abundant**, and **free of extra user effort**, but they need careful interpretation.

## Signals inside the text

| Signal | What it may indicate | Notes |
|--------|----------------------|-------|
| **Explicit correction** ("No, I meant the other one") | The previous answer was wrong or misunderstood | Strong negative signal, and the correction itself can be a training example |
| **Rephrasing the same request** | Answer missed the mark | Compare similarity of consecutive user messages |
| **Clarification the model should not have needed** | The model failed to ask or infer | Useful for improving prompts |
| **Expressions of frustration, repetition, or escalation** ("this is useless", repeated capitals, "talk to a human") | Dissatisfaction | Needs a sentiment or intent classifier; sensitive to language and culture |
| **Thanks, praise, or confirmation** | Satisfaction | Can be polite rather than sincere |
| **Follow-up questions that build on the answer** | The answer was useful and the user trusts it | Positive, but can also mean the answer raised confusion |
| **Asking to continue, expand, or give examples** | Engagement | Context dependent |
| **Request to change tone, length, or format** | Preference mismatch | A direct source of style preferences |
| **Pointing out errors** ("that code does not compile", "that is not true") | Specific failure | High-value for evaluation sets |
| **Early termination of the conversation after an answer** | Either success (got what they needed) or failure (gave up) | Ambiguous alone; combine with other signals |
| **Language switch or request for a human** | Failure to meet needs | Escalation signal |

## Signals from behavior around the text

| Behavior | Interpretation |
|----------|----------------|
| **Regenerate** | Dissatisfaction with the response (or curiosity); compare the chosen variant |
| **Edit the output** | The edit shows what the user wanted: a ready-made improved example |
| **Copy, export, or accept a suggestion** | Positive (it was useful enough to use) |
| **Rejecting a suggestion** | Negative |
| **Stopping generation early** | Wrong direction or too long |
| **Scrolling away, long dwell, or immediate leave** | Weak and ambiguous |
| **Follow-up in another channel** (contacting support after the bot) | The bot failed |
| **Returning to the product** | Long-term value |

Choose signals that fit your product; a coding assistant's "accepted suggestion" is a very strong signal, while a general chatbot's "copy" is weak.

## Turning signals into labels

1. **Define signals precisely** (for example, "regenerate within 30 seconds of a response").
2. **Extract with rules, classifiers, or a judge model** (for instance, classify each user turn as correction, approval, rephrase, escalation, neutral). Validate the extractor against human labels first ([AI as a Judge](../ch03/ch03_4_ai_as_a_judge.md)).
3. **Attach each signal to the response it reacts to** (the previous assistant turn, or a specific earlier one).
4. **Aggregate carefully**: one signal is noisy; patterns across many conversations are informative.
5. **Link to the trace** so a negative signal leads you to the cause ([Logs and Traces](ch10_2_2_logs_and_traces.md)).

### Worked example: a satisfaction proxy

Out of 10,000 conversations in a week, a classifier flags 800 with an explicit correction or escalation. That gives an implicit **dissatisfaction rate** of 800 / 10,000 = **8%**. If it moves to 12% after a prompt change, that is a regression worth investigating, even if no one clicked a thumbs-down. Check the classifier's precision on a labeled sample before trusting the trend. (Illustrative figures.)

## Building training and evaluation data from conversations

| Signal | Possible data |
|--------|---------------|
| **User edits an answer** | (prompt, edited answer) as an SFT example, or (edited = chosen, original = rejected) as a preference pair |
| **Regenerate and then accept the second** | (second = chosen, first = rejected) pair, with caution |
| **User correction in the next turn** | The corrected answer as an example; the original as a negative |
| **Flagged failures** | Regression cases with expected behavior written by reviewers |
| **Accepted suggestions** | Positive examples |

Rules before using any of it: **remove personal data**, check **consent and policy**, **review a sample for quality**, **deduplicate**, and keep a **human-checked evaluation set** separate from training data ([Clean and Filter Data](../ch08/ch08_3_3_clean_and_filter_data.md), [Deduplicate Data](../ch08/ch08_3_2_deduplicate_data.md)).

## Conversation-level versus turn-level

- **Turn-level:** was this response good? Signals attach to a specific answer.
- **Conversation-level:** did the user achieve their goal? Needs **task success** judgment across the whole session, often via a judge model or human review of samples.
- Long conversations can **drift**, with early errors causing later frustration; trace back to the first bad turn.

## Pitfalls

- **Over-reading polite language**: "thanks" can mean "I give up".
- **Sentiment classifiers fail across languages, dialects, and sarcasm.**
- **Regeneration is ambiguous**: some users regenerate for variety.
- **Selection effects**: only certain users edit or correct; see [Feedback Limitations](ch10_4_3_feedback_limitations.md).
- **Feedback about the wrong component**: the cause may be retrieval or a tool, not the model.
- **Privacy**: conversational feedback is conversation content; apply logging and retention rules.

## Takeaways

- Conversations carry rich implicit feedback: corrections, rephrasing, frustration, thanks, edits, regenerations, and accepted suggestions.
- Define signals precisely, extract them with validated classifiers, attach them to the right response, and link them to traces.
- Edits, corrections, and accepted-versus-rejected outputs can become evaluation cases and training or preference data, after privacy, consent, and quality checks.
- Interpret signals cautiously: many are ambiguous.

## Self-check questions

1. List five conversational signals of dissatisfaction.
2. How would you build a preference pair from a user's edit?
3. Why must a feedback classifier be validated before trusting a trend?

## Hands-on tie-in with this roadmap

- [Day 130: Online evaluation](../../days/day127_day133/day130.md): sampling traffic, judge scoring, and user feedback signals.
- [Day 170: Iterate with users](../../days/day169_day175/day170.md): feedback log and prioritized fixes.

Next: [Feedback Design](ch10_4_2_feedback_design.md)

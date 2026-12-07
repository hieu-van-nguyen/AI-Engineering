# 10.4 User Feedback

[Book index](../../ai_engineering_book.md) · Previous: [AI Pipeline Orchestration](ch10_3_ai_pipeline_orchestration.md) · Next: [Extracting Conversational Feedback](ch10_4_1_extracting_conversational_feedback.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Users are the ultimate judges of an AI application, and their behavior is a rich source of information about what works. **User feedback** is both a **monitoring signal** (is quality changing?) and a **data source** (examples for evaluation, finetuning, and preference training). Teams that capture and use feedback well build a **data flywheel**: usage produces feedback, feedback improves the product, and a better product attracts more usage ([Data Acquisition and Annotation](../ch08/ch08_1_4_data_acquisition_and_annotation.md)).

## Why feedback is special in AI products

| Reason | Detail |
|--------|--------|
| **Open-ended outputs** | There is no single "correct" answer to compare against; users are the best judges of usefulness |
| **Conversational interfaces** | Users reveal satisfaction in what they type next, not only in buttons |
| **Personalization** | Feedback shows individual preferences |
| **Competitive advantage** | Proprietary feedback data is hard for others to copy |
| **Continuous change** | Feedback shows drift in needs and language ([Drift Detection](ch10_2_3_drift_detection.md)) |

## Explicit versus implicit feedback

| Type | Examples | Strengths | Weaknesses |
|------|----------|-----------|------------|
| **Explicit** | Thumbs up or down, star ratings, written comments, bug reports, surveys, choosing between two answers | Clear intent | Rare (most users never click), biased toward extremes |
| **Implicit** | Regenerating, editing the output, copying it, accepting a suggestion, rephrasing the question, abandoning the session, follow-up messages, time spent | Abundant, collected without effort | Ambiguous; needs interpretation |

Good products use both: implicit signals for coverage and explicit signals for clarity.

## How feedback is used

| Use | Example |
|-----|---------|
| **Monitoring** | Track satisfaction rate, regeneration rate, and complaints as quality indicators ([Metrics](ch10_2_1_metrics.md)) |
| **Debugging** | Link negative feedback to the full trace to find the cause ([Logs and Traces](ch10_2_2_logs_and_traces.md)) |
| **Evaluation data** | Turn failures into regression cases; label with a guideline ([Step 3. Define Evaluation Methods and Data](../ch04/ch04_3_3_step_3_define_evaluation_methods_and_data.md)) |
| **Training data** | Edits become supervised examples; accepted-versus-rejected outputs become preference pairs ([Preference Finetuning](../ch02/ch02_3_2_preference_finetuning.md)) |
| **Product decisions** | Which features matter, where users struggle |
| **Personalization** | Adapting behavior to a user, within privacy rules |

## What this section covers

| Topic | Question |
|-------|----------|
| [Extracting Conversational Feedback](ch10_4_1_extracting_conversational_feedback.md) | What signals can you read from the conversation itself? |
| [Feedback Design](ch10_4_2_feedback_design.md) | How should you ask for and collect feedback in the interface? |
| [Feedback Limitations](ch10_4_3_feedback_limitations.md) | What biases and pitfalls make feedback misleading? |

## Privacy and consent come first

Feedback often includes conversation content. Before collecting or reusing it: tell users what you collect and why, get required consent, redact personal data, limit retention and access, and do not use it for training unless policy and consent allow. See [Logs and Traces](ch10_2_2_logs_and_traces.md) and [Day 137: Data protection](../../days/day134_day140/day137.md).

## Self-check questions

1. Give two examples each of explicit and implicit feedback.
2. How can feedback become evaluation data, and how can it become training data?
3. What must you do before reusing conversation content for training?

## Hands-on tie-in with this roadmap

- [Day 164: Review](../../days/day162_day168/day164.md): demo to a colleague and collect feedback.
- [Day 170: Iterate with users](../../days/day169_day175/day170.md): capture feedback and failures from real users.

Next: [Extracting Conversational Feedback](ch10_4_1_extracting_conversational_feedback.md)

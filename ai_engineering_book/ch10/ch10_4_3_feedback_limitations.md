# 10.4.3 Feedback Limitations

[Book index](../../ai_engineering_book.md) · [User feedback](ch10_4_user_feedback.md) · Previous: [Feedback Design](ch10_4_2_feedback_design.md) · Next: [Summary](ch10_5_summary.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Recognize the biases and pitfalls that make user feedback misleading, and how to reduce the risk of acting on bad signals.

Figures are illustrative arithmetic.

## Feedback is evidence, not truth

User feedback is valuable but imperfect. Treating it as ground truth can steer a product in the wrong direction, or degrade a model trained on it.

## Biases in who gives feedback

| Bias | What happens | Effect |
|------|--------------|--------|
| **Selection (self-selection) bias** | Only some users give feedback: the very happy, the very unhappy, or the engaged | Ratings do not represent typical users |
| **Non-response bias** | Silent users may be satisfied, or may have quietly left | A low complaint rate does not prove satisfaction |
| **Survivorship bias** | You only hear from users who stayed | Misses reasons people abandoned the product |
| **Segment skew** | Feedback comes from power users, one region, or one language | Weak coverage of others |
| **Novelty and mood effects** | Early excitement or a bad day shapes reactions | Noise unrelated to quality |

### Worked example: a rosy number

With 200 ratings from 10,000 responses, 75% positive tells you about the 2% who rated, not the other 98%. Even the statistical margin is about ±6 points. If unhappy users mostly leave without clicking, the true satisfaction could be much lower. Always report **the response rate next to the score**. (Illustrative figures.)

## Biases in how feedback is given

| Bias | What happens |
|------|--------------|
| **Position bias** | In side-by-side comparisons, users prefer the first (or second) option more often ([Challenges of Comparative Evaluation](../ch03/ch03_5_1_challenges_of_comparative_evaluation.md)) |
| **Length and style bias** | Longer, more confident, more polished answers get approved, even when wrong |
| **Sycophancy reinforcement** | Users reward answers that agree with them; training on that can make a model flatter instead of inform |
| **Leading design** | Wording, button size, and defaults push responses |
| **Politeness** | Users say "thanks" or give a thumbs-up to be nice |
| **Low expertise** | Users cannot verify correctness in specialized topics (medical, legal, code), so approval is not accuracy |
| **Anchoring** | Earlier answers in the session influence later ratings |
| **Fatigue** | Too many prompts lead to careless clicks |

The "approval is not correctness" problem is the most dangerous: a model trained to maximize thumbs-up can become more persuasive without becoming more accurate.

## Ambiguity of implicit signals

- **Regeneration** can mean dissatisfaction or curiosity.
- **Copying** may mean "useful" or "I will check this elsewhere".
- **Leaving** after an answer may be success or giving up.
- **Long sessions** may mean engagement or struggle.

Interpret signals in combination, validate them against human-labeled samples, and be modest about what any single signal proves ([Extracting Conversational Feedback](ch10_4_1_extracting_conversational_feedback.md)).

## Feedback loops and gaming

| Problem | Explanation |
|---------|-------------|
| **Degenerate feedback loops** | A model trained on its own popularity signal reinforces what is already shown, narrowing variety and amplifying bias |
| **Metric gaming (Goodhart's law)** | When a feedback metric becomes the target, systems and people optimize the metric rather than real quality |
| **Engagement versus value** | Optimizing for time spent or clicks can make the product worse for users |
| **Manipulation and spam** | Attackers or interest groups can flood feedback channels, or poison training data built from feedback |
| **Prompt-injection through feedback text** | Comments are untrusted input; never let them flow into prompts or tools unchecked |

## Practical limits on using feedback as training data

- **Noisy labels**: a thumbs-up is a weak label; quality filtering is needed ([Clean and Filter Data](../ch08/ch08_3_3_clean_and_filter_data.md)).
- **Imbalance**: negative examples are fewer or more extreme than typical failures.
- **Privacy and consent** limit what you may reuse ([Data Acquisition and Annotation](../ch08/ch08_1_4_data_acquisition_and_annotation.md)).
- **Distribution shift**: feedback comes from the old model's outputs, so it describes the old model's behavior; new models may fail differently.
- **Contamination**: using the same feedback data for training and evaluation inflates scores ([Deduplicate Data](../ch08/ch08_3_2_deduplicate_data.md)).
- **Delayed or missing outcomes**: the true result of advice or an action may appear much later.

## How to reduce the risk

1. **Triangulate**: combine explicit and implicit feedback with judge scores and **human-reviewed samples** against a written guideline ([Step 2. Create an Evaluation Guideline](../ch04/ch04_3_2_step_2_create_an_evaluation_guideline.md)).
2. **Report coverage**: response rates and who responded, with every metric.
3. **Sample non-responders**: occasionally review interactions with no feedback, to see what silence hides.
4. **Randomize and de-bias** the interface (positions, wording, defaults).
5. **Use expert review** where users cannot judge correctness.
6. **Separate "liked" from "correct"**: track both, and do not optimize one at the expense of the other.
7. **Keep a held-out, human-labeled evaluation set** that feedback-trained models never see.
8. **Check for sycophancy and style bias** explicitly in evaluations.
9. **Monitor for manipulation**: unusual bursts, coordinated patterns.
10. **Move slowly with training on feedback**: start with evaluation and analysis, then use cleaned subsets for finetuning, with rollback ([Finetuning Tactics](../ch07/ch07_4_3_finetuning_tactics.md)).
11. **Protect users**: privacy-preserving collection, minimal retention, clear consent.

## When feedback is most trustworthy

- When users **can verify outcomes** (code passes tests; the suggestion ran correctly).
- When the signal is **tied to action** (accepted, edited, used).
- When there is **volume and diversity** across user segments.
- When confirmed by **independent signals** (judges, tests, experts).

## Takeaways

- Feedback is biased by who responds, how it is asked, and what users can verify; approval is not correctness.
- Implicit signals are ambiguous; feedback loops can narrow behavior, be gamed, or be manipulated.
- Triangulate with expert review and judge scores, report response rates, keep a held-out human-labeled set, and treat comments as untrusted input.
- Use feedback to train cautiously, with cleaning, consent, and rollback.

## Self-check questions

1. Why might a 90% thumbs-up rate be misleading?
2. What is the danger of training a model to maximize user approval?
3. Name three ways to reduce position bias and fatigue in a feedback interface.
4. Why should you occasionally review interactions that received no feedback?

## Hands-on tie-in with this roadmap

- [Day 82: Generation eval](../../days/day78_day84/day82.md): calibrate automated judges against human labels.
- [Day 130: Online evaluation](../../days/day127_day133/day130.md): combine judge scoring with user feedback signals.
- [Day 170: Iterate with users](../../days/day169_day175/day170.md): a feedback log and prioritized fixes from real users.

Next: [Summary](ch10_5_summary.md)

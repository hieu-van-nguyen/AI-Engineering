# 10.4.2 Feedback Design

[Book index](../../ai_engineering_book.md) · [User feedback](ch10_4_user_feedback.md) · Previous: [Extracting Conversational Feedback](ch10_4_1_extracting_conversational_feedback.md) · Next: [Feedback Limitations](ch10_4_3_feedback_limitations.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Design how and when to ask for feedback, so you get useful signals without annoying users or collecting more data than you should.

Figures are illustrative arithmetic.

## Design questions

| Question | Options |
|----------|---------|
| **What do you want to learn?** | Overall satisfaction, correctness, tone, specific failure types, preferences between answers |
| **When to ask?** | After each answer, at the end of a task, at a moment of friction, rarely |
| **How to ask?** | Button, comment box, choice between options, inline edit, survey |
| **Who to ask?** | Everyone, a sample, only some segments, or only on risky answers |
| **What will you do with it?** | Monitoring, debugging, evaluation, training; this decides how precise and how private it must be |

Start from the decision the feedback will inform; collect nothing you will not use.

## Principles

1. **Make it effortless**: one click beats a form. Every extra step cuts participation.
2. **Make it natural**: build feedback into the flow of work, not a separate chore.
3. **Be specific when it matters**: "Was this accurate?" is more actionable than "Rate this".
4. **Capture context automatically**: attach the conversation, response ID, versions, and route so you do not depend on the user to describe the problem ([Logs and Traces](ch10_2_2_logs_and_traces.md)).
5. **Show that feedback matters**: acknowledge it, and visibly improve things; users give more when they see results.
6. **Be honest and respectful about data use**: say what is recorded, who sees it, and how it is used.
7. **Avoid leading or manipulative designs.**

## Common mechanisms

| Mechanism | Good for | Cautions |
|-----------|----------|----------|
| **Thumbs up and down** | Lightweight satisfaction signal | Sparse and biased; low information about why |
| **Thumbs plus reason chips** ("incorrect", "unhelpful", "unsafe", "too long") | Failure classification with little effort | Keep options few and clear |
| **Free-text comment** | Rich detail | Low response rate; needs analysis and redaction |
| **Star or numeric rating** | Trend tracking | Scale interpretation varies among users |
| **Side-by-side comparison** ("which is better?") | Clean preference data for training and evaluation | Users must spend effort; position bias ([Challenges of Comparative Evaluation](../ch03/ch03_5_1_challenges_of_comparative_evaluation.md)) |
| **Inline edit or suggestion** | Showing the exact desired output | Only for editable outputs; very high value |
| **Accept or reject for suggestions** | Coding and writing assistants | Strong implicit signal |
| **Regenerate with options** ("more concise", "more detailed") | Preference and style signals | Make sure the options reflect real needs |
| **Report a problem** | Safety, legal, or serious errors | Route to a human triage process |
| **Occasional survey** | Overall satisfaction and goals | Low frequency to avoid fatigue |
| **Human review of samples** (internal) | High-quality labels | Costly; sample wisely |

## Placement and timing

- **Near the output**, where the reaction happens.
- **After the user has had time to evaluate** (for example, after a code suggestion has run, not the instant it appears).
- **At friction points**: when the user regenerates, abandons, or escalates, a short "What went wrong?" is more informative.
- **Rarely for routine cases, always available for problems.** Asking after every answer trains users to ignore the prompt.
- **For agents**, ask at task completion and at approval gates, with the trajectory attached.

## Designing for useful data

### Sampling and targeting

You do not need feedback on everything. **Ask more often** for new features, low-confidence answers, safety-relevant topics, and slices where you have little data, and **less often** where you already have plenty.

### Labels and consistency

If several mechanisms collect the same concept, **unify the definitions** (what counts as "helpful"). Keep a stable schema and version it.

### Linking to context

Every feedback event should carry: response ID, conversation ID, timestamp, model and prompt versions, route, retrieved sources, and the user's (pseudonymous) segment, so you can analyze patterns and debug causes.

### Avoiding bias in collection

- **Randomize** positions in comparisons.
- **Do not prime** with leading wording.
- **Offer neutral and negative options** as easily as positive ones.
- **Track who responds** versus who does not, so you can reason about bias ([Feedback Limitations](ch10_4_3_feedback_limitations.md)).

### Worked example: expected volume

Of 10,000 responses, only 2% receive a thumbs rating: **200 ratings**. If 150 are positive, the positive share among raters is 150 / 200 = **75%**. With 200 ratings the sampling uncertainty alone is about ±6 points (standard error sqrt(0.75 × 0.25 / 200) ≈ 0.031, times 1.96 ≈ 0.060). That is before accounting for the fact that raters are not typical users. Plan how much feedback you need to detect the changes you care about, and add implicit signals to widen coverage. (Illustrative figures.)

## Privacy, consent, and safety

- **Consent and notice**: be clear about what is collected, and honor opt-outs and applicable regulations.
- **Data minimization**: store only what you need.
- **Redaction**: scrub personal data from comments and attached conversation content ([Day 137: Data protection](../../days/day134_day140/day137.md)).
- **Access and retention**: restrict who sees raw feedback and delete on schedule.
- **Training use**: do not train on feedback data unless policy and consent allow; keep a record of provenance ([Data Acquisition and Annotation](../ch08/ch08_1_4_data_acquisition_and_annotation.md)).
- **Handle serious reports**: safety or legal reports need a defined human process, not just a database row.
- **Abuse**: feedback channels can be spammed or manipulated; rate-limit and monitor for coordinated behavior. Treat free text as untrusted input.

## Closing the loop

| Step | Practice |
|------|----------|
| **Triage** | Review new negative feedback regularly; cluster by cause |
| **Fix** | Prompt, retrieval, data, or model changes; track which feedback each fix addresses |
| **Test** | Add failures as regression cases ([Day 131: Regression testing](../../days/day127_day133/day131.md)) |
| **Release** | Roll out with monitoring |
| **Tell users** | Where appropriate, let them know their feedback led to improvements |

## Takeaways

- Start from the decision the feedback will inform; make giving it effortless and natural.
- Combine lightweight explicit mechanisms (thumbs with reasons, comparisons, inline edits) with implicit signals; ask more where data is scarce or risk is high.
- Attach full context to every event, randomize and de-bias collection, and plan volume realistically.
- Respect privacy and consent, and close the loop from triage to tests to release.

## Self-check questions

1. Why add reason chips to a thumbs-down button?
2. When is the best moment to ask for feedback on a code suggestion?
3. With 10,000 responses and a 1.5% rating rate, how many ratings do you get?
4. List four items every feedback event should carry for later analysis.

## Hands-on tie-in with this roadmap

- [Day 86: API + UI](../../days/day85_day91/day86.md): add a simple feedback control to a RAG app.
- [Day 170: Iterate with users](../../days/day169_day175/day170.md): capture feedback and failures from real users.
- [Day 131: Regression testing](../../days/day127_day133/day131.md): turn feedback into regression cases.

Next: [Feedback Limitations](ch10_4_3_feedback_limitations.md)

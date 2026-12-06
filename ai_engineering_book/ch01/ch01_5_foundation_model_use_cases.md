# 1.2 Foundation Model Use Cases

[Book index](../../ai_engineering_book.md) · Previous: [From Foundation Models to AI Engineering](ch01_4_from_foundation_models_to_ai_engineering.md) · Next: [Coding](ch01_5_1_coding.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Foundation models are general, so the list of possible applications is long. The useful question is not "what can the model do?" but "which problems are worth solving with it, and how will I know it works?". This section surveys the common categories so you can recognize patterns and reuse them.

## The eight use case categories

| # | Category | Typical tasks | Notes |
|---|----------|---------------|-------|
| 1 | [Coding](ch01_5_1_coding.md) | Autocomplete, code generation, explanation, test writing, migration, debugging | Output can be checked by running it. |
| 2 | [Image and Video Production](ch01_5_2_image_and_video_production.md) | Generating and editing images, short video, design assets, marketing visuals | Quality is subjective; rights and misuse matter. |
| 3 | [Writing](ch01_5_3_writing.md) | Drafting, rewriting, summarizing, translating, copy for email and ads | Fluent text can still be wrong or off-brand. |
| 4 | [Education](ch01_5_4_education.md) | Tutoring, personalized practice, feedback, lesson and quiz generation | Accuracy and pedagogy both matter. |
| 5 | [Conversational Bots](ch01_5_5_conversational_bots.md) | Support agents, companions, role play, assistants inside products | Needs memory, tone, and safe behavior. |
| 6 | [Information Aggregation](ch01_5_6_information_aggregation.md) | Summarizing, searching, answering over documents, meetings, and feeds | Faithfulness to sources is the core risk. |
| 7 | [Data Organization](ch01_5_7_data_organization.md) | Extraction, classification, tagging, deduplication, turning messy data into structure | Usually has measurable ground truth. |
| 8 | [Workflow Automation](ch01_5_8_workflow_automation.md) | Agents that use tools to complete multi-step tasks | Errors compound; permissions and oversight needed. |

## Patterns across the categories

- **Consumer vs enterprise.** Consumer products tolerate more risk and value creativity and engagement. Enterprise products value reliability, data privacy, and auditability, and often involve internal data.
- **Closed-ended vs open-ended tasks.** Classification and extraction have right answers and are easier to evaluate. Writing and image generation are open-ended, so you need rubrics, human review, or AI judges.
- **Human in the loop.** Many successful applications keep a person in charge: the model drafts, the person approves. Autonomy is added only where errors are cheap or reversible.
- **Assist before automate.** Start with suggestions, then move to automation as evidence of quality accumulates.
- **Composition.** Real products combine categories, for example a support bot (conversation) that searches a knowledge base (information aggregation) and files a ticket (workflow automation).

## How to read this section as a builder

For each category ask:

1. What does a *correct* result look like, and who judges it?
2. What is the cost of a wrong answer?
3. Which adaptation lever fits first: prompting, retrieval, or finetuning?
4. What is the simplest version I can ship and measure?

These are the same questions the next section ([Planning AI Applications](ch01_6_planning_ai_applications.md)) turns into a workflow.

## Self-check questions

1. Why is code generation easier to evaluate than marketing copy?
2. Give one use case where a human should always stay in the loop and say why.
3. Describe a product that combines three of the eight categories.
4. How does the tolerance for errors differ between a consumer app and an enterprise tool?

## Hands-on tie-in with this roadmap

- [Day 22: Project design](../../days/day22_day28/day22.md): choose Project 1 by checking it against these categories (e.g., triage = data organization).
- [Day 91: Agent concepts](../../days/day85_day91/day91.md): where workflow automation fits among workflows and agents.

Next: [Coding](ch01_5_1_coding.md)

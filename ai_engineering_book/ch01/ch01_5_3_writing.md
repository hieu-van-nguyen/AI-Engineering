# 1.2.3 Writing

[Book index](../../ai_engineering_book.md) · [Use cases overview](ch01_5_foundation_model_use_cases.md) · Previous: [Image and Video Production](ch01_5_2_image_and_video_production.md) · Next: [Education](ch01_5_4_education.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## What it is

Using language models to draft, edit, and transform text. Text generation is the native strength of language models, so writing assistance appears in consumer tools, office software, marketing platforms, and internal business workflows.

## Typical tasks

- **Drafting:** emails, reports, product descriptions, blog posts, social media copy.
- **Rewriting:** change tone, simplify, shorten, fix grammar, adapt for an audience.
- **Summarizing and expanding:** condense long documents, or flesh out bullet points.
- **Translation and localization:** convert between languages and adapt to local conventions.
- **Structured business writing:** proposals, job descriptions, SEO content, legal or compliance boilerplate (with review).
- **Creative writing:** brainstorming, story ideas, dialogue, with a person steering.

## Why foundation models fit

- Fluent text at low marginal cost removes the blank-page problem.
- The same model handles many styles and formats with only instructions and examples.
- Writing is a high-volume, repeated activity in most organizations, so even small time savings add up.

## Challenges and risks

- **Fluent but false.** Text can read well and contain invented facts, figures, or citations.
- **Generic voice.** Output can be bland or recognizably machine-written without careful prompting.
- **Brand and policy compliance.** Tone, claims, and regulated wording must be controlled.
- **Originality and attribution.** Concerns about copied phrasing and disclosure of AI assistance.
- **Quality drift.** Models change between versions, which can alter the style of existing flows.

## Evaluation angle

Writing is open-ended, so evaluation combines:

- **Rubrics** for clarity, tone, correctness, length, and format.
- **Human review** on a sample, plus pairwise comparisons between prompt versions.
- **AI judges** with clear criteria, calibrated against human ratings.
- **Rule-based checks**: required fields present, banned claims absent, length limits respected.

## Builder tips

- Provide the audience, purpose, constraints, and a good example.
- Separate drafting from fact-checking: ground factual claims in provided sources.
- Keep humans responsible for what is sent or published; track edits made by reviewers as a quality signal.

## Takeaways

- Writing assistance has low technical difficulty to start and high difficulty to make consistently good.
- Control of tone and factual grounding, not generation itself, is what you engineer.

## Self-check questions

1. Why is "reads well" an unreliable sign of correctness?
2. Describe two ways to evaluate a tone-rewriting feature.
3. When should a draft be grounded in provided source material?

## Hands-on tie-in with this roadmap

- [Day 11: Prompting basics](../../days/day8_day14/day11.md): compare prompt variants on a scored task.
- [Day 82: Generation eval](../../days/day78_day84/day82.md): faithfulness checks and judge calibration.

Next: [Education](ch01_5_4_education.md)

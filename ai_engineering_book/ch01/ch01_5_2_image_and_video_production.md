# 1.2.2 Image and Video Production

[Book index](../../ai_engineering_book.md) · [Use cases overview](ch01_5_foundation_model_use_cases.md) · Previous: [Coding](ch01_5_1_coding.md) · Next: [Writing](ch01_5_3_writing.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## What it is

Using generative models to create or edit visual media: still images, illustrations, product shots, short video clips, and design assets. Text-to-image and text-to-video systems turn a description into media; editing tools modify existing media.

## Typical tasks

- **Text-to-image:** generate a picture from a prompt.
- **Editing:** remove or replace objects, change style, extend a scene, restore or upscale.
- **Image-to-video and text-to-video:** animate a still, produce short clips.
- **Marketing and design:** ad variations, social posts, mockups, storyboards.
- **Personalization:** avatars, product images adapted to a customer or locale.
- **Entertainment and games:** concept art, textures, background assets.

## Why foundation models fit

- Visual content is expensive and slow to produce by hand, and many uses need many **variations**.
- Models trained on large image-text collections learn the link between language and visuals, so natural-language prompts become the interface.
- Quality is "good enough" for many drafts, thumbnails, and internal assets, which lowers the cost of exploration.

## Challenges and risks

- **Control.** Getting exact composition, text in images, hands, or brand-consistent style can take many attempts.
- **Consistency.** Keeping the same character or product across multiple images or video frames is hard.
- **Intellectual property.** Questions about training data and similarity to existing works. Check your organization's policy and the provider's terms.
- **Misuse.** Deepfakes, misleading imagery, and non-consensual content require safeguards, provenance labeling, and moderation.
- **Cost and latency.** Video generation is much heavier than text.

## Evaluation angle

Quality is largely subjective. Practical approaches:

- **Human preference** comparisons (A vs B) and rubrics (prompt adherence, aesthetics, brand fit).
- **Automated proxies** such as text-image alignment scores, with the caveat that they correlate only partially with human judgment.
- **Task-specific checks**: is the product shown correctly, is legible text present, are policies respected?

## Builder tips

- Treat prompts and settings as versioned assets; store the inputs used for each output.
- Add a human review step before publishing, and a content-safety filter on inputs and outputs.
- Start with low-risk uses (internal drafts, variations) before customer-facing media.

## Takeaways

- Visual generation shines when many variations are needed and perfection is not.
- Subjective quality, control, rights, and misuse are the main engineering concerns.

## Self-check questions

1. Why is evaluating generated images harder than evaluating generated code?
2. List two safeguards you would add to a public image-generation feature.
3. Which tasks tolerate imperfect images, and which do not?

## Hands-on tie-in with this roadmap

- [Day 138: Content safety](../../days/day134_day140/day138.md): moderation and policy checks that apply to generated media.
- [Day 180: Final milestone](../../days/day176_day180/day180.md): multimodal is one of the specialization paths to consider.

Next: [Writing](ch01_5_3_writing.md)

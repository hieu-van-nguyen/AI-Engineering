# 1.1.2 From Large Language Models to Foundation Models

[Book index](../../ai_engineering_book.md) · Previous: [From Language Models to Large Language Models](ch01_2_from_language_models_to_large_language_models.md) · Next: [From Foundation Models to AI Engineering](ch01_4_from_foundation_models_to_ai_engineering.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand why text-only models were not the end of the story, and what "foundation model" and "multimodal" mean.

## Limits of text-only models

Language is powerful, but people also work with images, video, audio, charts, 3D data, and structured records. A model limited to text cannot read a receipt photo, describe a chart, or follow a screen recording. Many real applications need more than one kind of input.

Also, the techniques that worked for text (self-supervision at scale) turned out to be applicable beyond text.

## Multimodal models

A **modality** is a kind of data: text, image, audio, video, and so on. A **multimodal model** can work with more than one.

- **Self-supervision extends beyond text.** For images, a model can learn from images paired with their captions found alongside them, without manual labeling. Contrastive training on image-text pairs (for example CLIP, 2021) taught models to place matching images and text close together in a shared space.
- **Generative image models** (diffusion-based text-to-image systems around 2022) produced images from text prompts.
- **Combined models** accept text plus images (and sometimes audio or video) as input and answer in text or another modality.

A model that handles only text is still often called an LLM; a model that handles several modalities is more precisely a **large multimodal model (LMM)**. In everyday use the terms blur.

## What a foundation model is

The term **foundation model** was popularized by a 2021 Stanford report. It describes a model that is:

- Trained on **broad data** at large scale, usually with self-supervision.
- **General purpose**: one model can be adapted to many downstream tasks.
- A **foundation** other systems are built on, so its strengths and flaws are inherited by everything above it.

The term signals two things at once: the importance of the model as a base layer, and the transition from "one model per task" to "one model, many tasks".

## Why this shift matters for builders

| Before | With foundation models |
|--------|------------------------|
| Separate model per task (sentiment, translation, extraction) | One model prompted for many tasks |
| Task-specific labeled data required | Often usable zero-shot or with a few examples |
| Each modality handled by separate systems | One system can combine text, images, and more |
| Model training was the main investment | Adaptation and system design are the main investment |

Consequences to keep in mind:

- **Shared weaknesses.** A flaw in the base model (bias, hallucination, a knowledge gap) affects every product built on it.
- **Concentration.** Training these models is expensive, so relatively few organizations train them, and most builders consume them.
- **Adaptation matters more.** Since the base is general, the work shifts to fitting it to a specific task and context.

## Takeaways

- Self-supervision at scale generalized from text to images, audio, and video, producing multimodal models.
- A foundation model is a broad, general, large-scale model that many applications build on.
- The move from task-specific models to general ones is what created room for a new role focused on adaptation and application.

## Self-check questions

1. What is a modality, and what makes a model multimodal?
2. Why can image models be trained with self-supervision using captions?
3. List three properties that make a model a "foundation" model.
4. Name one risk of many products sharing the same base model.

## Hands-on tie-in with this roadmap

- [Day 9: First API call](../../days/day8_day14/day9.md): compare two providers on the same prompt and see how similar capabilities are exposed.
- [Day 11: Prompting basics](../../days/day8_day14/day11.md): one model, many tasks, steered only by prompts.

Next: [From Foundation Models to AI Engineering](ch01_4_from_foundation_models_to_ai_engineering.md)

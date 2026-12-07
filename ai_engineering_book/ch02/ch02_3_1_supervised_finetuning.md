# 2.3.1 Supervised Finetuning

[Book index](../../ai_engineering_book.md) · [Post-training](ch02_3_post_training.md) · Previous: [Post-Training](ch02_3_post_training.md) · Next: [Preference Finetuning](ch02_3_2_preference_finetuning.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand how supervised finetuning (SFT) teaches a pretrained model to respond to instructions, and what makes SFT data good.

## What SFT does

SFT continues training the model on **(prompt, ideal response)** pairs. The training signal is the same next-token prediction as pretraining, but the data now shows the exact behavior you want: how to answer a question, summarize, write code, decline a harmful request, or follow a format.

Think of it as **learning by imitation**: the model copies the style and structure of the demonstrations.

## What the data looks like

- **Instruction-following examples:** question and answer, task and result.
- **Multi-turn conversations** with roles (system, user, assistant) laid out in a chat template.
- **Format and style demonstrations:** tone, length, structure, citation habits.
- **Safety demonstrations:** polite refusals and redirections for unsafe requests.
- **Task coverage:** brainstorming, extraction, classification, reasoning, coding, summarization, and more.

## Where demonstrations come from

- **Human-written examples** by trained annotators or domain experts. High quality but slow and costly.
- **Existing data reformatted** into instruction form.
- **Model-generated examples** (a stronger model writes responses, then people filter them). Cheap and fast; check the provider's terms for using outputs to train other models, and watch for inherited errors.
- **Real usage data**, with proper consent and privacy controls.

## What makes SFT data good

- **Quality over quantity.** A modest set of accurate, well-written, consistent examples often beats a large noisy one.
- **Diversity.** Cover varied tasks, phrasing, lengths, and difficulty.
- **Consistency.** Conflicting styles or rules in the data confuse the model.
- **Correctness.** Wrong or hallucinated answers teach the model to produce them.
- **Match to deployment.** The prompts should resemble what real users will send.

## Risks and limits

- SFT teaches *what an answer looks like*; if the demonstrator knows facts the model does not, the model may learn to **sound confident without knowing**. This is one proposed contributor to hallucination.
- It cannot fully express *which of two acceptable answers is better*; that is what preference finetuning addresses.
- Over-finetuning on a narrow set can reduce general ability or cause forgetting.

## SFT as an application tool

You can finetune a model on your own examples to enforce a format, voice, or domain vocabulary. Parameter-efficient methods such as LoRA update only a small number of added weights, making this cheaper. Before doing so, check whether prompting or retrieval already meets your targets, and build an evaluation set to measure the change. The finetuning chapter of the book covers this in depth.

## Takeaways

- SFT trains on demonstrations, using the same objective as pretraining but with instruction-style data.
- Data quality, diversity, and consistency determine the result.
- SFT sets baseline behavior; preference finetuning refines it.

## Self-check questions

1. What does an SFT example consist of?
2. Why might SFT on answers a model cannot verify encourage hallucination?
3. List three properties of a good SFT dataset.

## Hands-on tie-in with this roadmap

- [Day 56: PEFT/LoRA](../../days/day50_day56/day56.md): LoRA fine-tune on a toy instruction set.
- [Day 145: Dataset curation](../../days/day141_day147/day145.md): build a quality SFT dataset.
- [Day 146: Fine-tune run](../../days/day141_day147/day146.md): run SFT and track results.

Next: [Preference Finetuning](ch02_3_2_preference_finetuning.md)

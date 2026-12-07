# 2.3 Post-Training

[Book index](../../ai_engineering_book.md) · Previous: [Model Size](ch02_2_2_model_size.md) · Next: [Supervised Finetuning](ch02_3_1_supervised_finetuning.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

A pretrained model learns to continue text, not to be helpful or safe. Ask it a question and it may continue with more questions, or with text that merely looks like what usually follows. **Post-training** turns this raw predictor into an assistant that follows instructions and behaves acceptably.

## Pretraining vs post-training

| Aspect | Pretraining | Post-training |
|--------|-------------|---------------|
| Goal | Learn language and world knowledge | Shape behavior: follow instructions, be helpful, be safe |
| Data | Huge amounts of raw text | Smaller sets of curated demonstrations and preferences |
| Cost | Very high | Much lower, but not free |
| Signal | Predict the next token | Imitate good responses; prefer better over worse |

Post-training mostly **surfaces and steers** capabilities learned in pretraining rather than adding large amounts of new knowledge.

## The two main steps

1. [Supervised Finetuning (SFT)](ch02_3_1_supervised_finetuning.md): train on example conversations showing the desired responses.
2. [Preference Finetuning](ch02_3_2_preference_finetuning.md): train the model to produce responses people (or other models) prefer, using comparisons between outputs.

```
Pretrained model -> SFT -> Preference finetuning -> Assistant-style model
```

Providers run these steps at large scale. Application teams can apply lighter versions of the same ideas through finetuning services or open-source tooling.

## Why builders should care

- **Behavior differences between models** (tone, refusals, verbosity, formatting) mostly come from post-training, not from pretraining.
- **Model versions** change behavior when providers update post-training, which can alter your application.
- **Your own finetuning** uses the same machinery: examples for SFT, preference pairs for alignment-style tuning.

## Self-check questions

1. Why does a pretrained model not behave like an assistant by default?
2. How do pretraining and post-training differ in data and goal?
3. Why might your application's behavior change when a provider updates a model?

## Hands-on tie-in with this roadmap

- [Day 54: Pretraining & alignment](../../days/day50_day56/day54.md): conceptual overview of pretraining, SFT, and RLHF/DPO.

Next: [Supervised Finetuning](ch02_3_1_supervised_finetuning.md)

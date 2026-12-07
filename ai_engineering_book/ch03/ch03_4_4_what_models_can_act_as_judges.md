# 3.4.4 What Models Can Act as Judges?

[Book index](../../ai_engineering_book.md) · [AI as a judge](ch03_4_ai_as_a_judge.md) · Previous: [Limitations of AI as a Judge](ch03_4_3_limitations_of_ai_as_a_judge.md) · Next: [Ranking Models with Comparative Evaluation](ch03_5_ranking_models_with_comparative_evaluation.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Decide which kind of model to use as a judge, and understand the options beyond a general-purpose assistant.

## Option 1: A strong general-purpose model

The most common choice: prompt a capable general model with your rubric. Pros: no training, flexible, easy to change. Cons: cost, latency, bias, and dependency on a provider.

**Should the judge be stronger than the model being judged?**

- *Argument for a stronger judge:* a judge that is weaker than the generator may miss mistakes it cannot recognize.
- *Argument that it is not required:* verifying an answer is often easier than producing one, so a judge can sometimes assess outputs from a stronger model. Reference answers and source documents make this easier.

Practical stance: use the **strongest judge you can afford** for critical evaluations, and test whether a cheaper judge matches human labels on your task.

## Option 2: Self-evaluation

A model judging its own output is cheap and can catch some errors (self-critique), but it is exposed to **self-preference bias**: it tends to like its own style and may repeat the same blind spots. Use another model or a human check for important decisions.

## Option 3: Specialized scorer models

Models trained specifically to evaluate rather than to chat:

| Type | Input | Output | Notes |
|------|-------|--------|-------|
| **Reward model** | Prompt and response | A scalar quality score | Used in preference training and for ranking candidate answers |
| **Preference (pairwise) model** | Prompt and two responses | Which is better, or a probability | Fits comparison tasks directly |
| **Fine-tuned judge model** | Rubric, input, output | Score or label with reasoning | Smaller, cheaper, more consistent once trained on judgments; needs labeled data and upkeep |
| **Classifier or guard model** | Text | Safety or policy labels | Fast, narrow, good for moderation |

Specialized scorers are cheaper to run and more consistent on the task they were trained for, but they can fail outside it, so evaluate them on your data.

## Option 4: Panels and ensembles

Combine several judges (different models or different prompts) and aggregate with a majority vote or an average. This reduces individual biases and random variance, at higher cost. Disagreement between judges is a useful signal for routing items to human review.

## Option 5: Humans in the loop

Humans remain the reference for calibration. A common hybrid: AI judges handle volume, and humans review samples, disagreements, and high-stakes cases.

## Choosing: a checklist

- **Validation:** does it agree with human labels on a sample from your task?
- **Cost and latency:** can you afford it at your evaluation volume?
- **Consistency:** how stable are scores across repeated runs?
- **Independence:** is it different from the model being judged, to limit self-preference?
- **Privacy and policy:** may your data be sent to this provider, or must the judge run in your own environment?
- **Versioning:** can you pin the version and re-run calibration when it changes?
- **Coverage:** does it handle your languages, domains, and modalities?

## Takeaways

- General strong models are the default judges; specialized reward, preference, and fine-tuned judges are cheaper and more consistent where trained.
- Prefer a judge from a different model family than the one being evaluated.
- Panels reduce bias; humans calibrate and handle hard cases.

## Self-check questions

1. Give one argument for and one against requiring the judge to be stronger than the judged model.
2. What is a reward model, and where else is it used besides evaluation?
3. Why does a panel of judges help, and what does it cost?

## Hands-on tie-in with this roadmap

- [Day 82: Generation eval](../../days/day78_day84/day82.md): pick a judge, write prompts, and calibrate on human labels.
- [Day 130: Online evaluation](../../days/day127_day133/day130.md): decide which judge runs on production samples.

Next: [Ranking Models with Comparative Evaluation](ch03_5_ranking_models_with_comparative_evaluation.md)

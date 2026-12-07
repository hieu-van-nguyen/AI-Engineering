# 8.2.1 Why Data Synthesis

[Book index](../../ai_engineering_book.md) · [Augmentation and synthesis](ch08_2_data_augmentation_and_synthesis.md) · Previous: [Data Augmentation and Synthesis](ch08_2_data_augmentation_and_synthesis.md) · Next: [Traditional Data Synthesis Techniques](ch08_2_2_traditional_data_synthesis_techniques.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## Goal

Understand the reasons to synthesize data and the limits that keep it from being a free lunch.

## Reasons to synthesize

| Reason | Explanation |
|--------|-------------|
| **Increase quantity** | When real data is scarce, generate more to reach a useful size ([Data Quantity](ch08_1_3_data_quantity.md)) |
| **Increase coverage** | Create examples for rare, hard, or missing cases: edge conditions, unusual formats, underrepresented classes or languages ([Data Coverage](ch08_1_2_data_coverage.md)) |
| **Increase quality** | A strong model can write consistent, well-formatted responses, sometimes better than hurried human ones, especially for tool-use traces or reasoning steps |
| **Mitigate privacy concerns** | Generate realistic but artificial records instead of using real personal data (verify that they do not copy real records) |
| **Lower cost and time** | Generated examples can be far cheaper than expert annotation, particularly when humans only review |
| **Create data that does not exist yet** | New products, new tools, or hypothetical scenarios (for example, simulated conversations before launch) |
| **Create data that is dangerous to collect** | Failure scenarios, safety tests, and adversarial cases, handled conceptually and with care |
| **Distill a capability** | Capture a strong model's behavior to train a smaller one ([Model Distillation](ch08_2_4_model_distillation.md)) |

## Typical uses by stage

| Stage | Example uses of synthetic data |
|-------|--------------------------------|
| Pretraining | Rewriting or generating text for scarce domains; textbook-style data |
| Instruction finetuning | Generating instructions and responses; tool-use and multi-turn dialogues |
| Preference finetuning | Producing candidate responses and ranking them |
| Evaluation | Generating test questions and edge cases, then human-checking them |

## Limitations and risks

| Limitation | Why it matters |
|------------|----------------|
| **Quality is uneven** | Generated examples can be wrong, shallow, or off-task; unverified synthetic data adds noise |
| **Low diversity** | Generators repeat patterns, phrasings, and topics; the dataset looks large but covers little |
| **Superficial imitation** | A student may copy the style of a strong model without its reasoning, and can pick up its mistakes |
| **Model collapse risk** | Repeatedly training models on model-generated data can narrow the distribution and lose rare content, especially without fresh real data |
| **Inherited bias and errors** | The generator's biases and blind spots flow into the new data |
| **Legal and terms-of-use limits** | Provider terms may restrict training on their outputs; check before you begin |
| **Contamination** | Generated items may resemble benchmark or test content ([Navigating Public Benchmarks](../ch04/ch04_2_3_navigating_public_benchmarks.md)) |
| **Evaluation circularity** | Judging a model with the same family of model that produced its training data can mislead ([Limitations of AI as a Judge](../ch03/ch03_4_3_limitations_of_ai_as_a_judge.md)) |

## When synthesis works best

- The task has a **verifiable answer** (code that runs, math with a checkable result, structured output that validates), so bad samples can be filtered automatically.
- You can **anchor generation on real material** (documents, schemas, seed examples), which keeps content grounded.
- A **human-checked sample** estimates the error rate.
- The data **supplements** real data rather than replacing it.

## When to be careful

- Open-ended quality judgments with no way to verify.
- Specialized domains where the generator lacks knowledge, since it will invent plausible nonsense.
- Safety-critical behaviors, where errors are costly.

## Takeaways

- Synthesis can add quantity, coverage, and consistency, protect privacy, cut cost, and create data that does not exist.
- Its limits are uneven quality, low diversity, inherited errors, possible model collapse, and legal constraints.
- It works best with verifiable outputs, grounding in real material, human spot checks, and real evaluation data.

## Self-check questions

1. Give four reasons to synthesize data and one risk of each.
2. Why is "verifiable output" so useful for synthetic data?
3. What is model collapse, and how can you reduce the risk?

## Hands-on tie-in with this roadmap

- [Day 76: Retrieval eval set](../../days/day71_day77/day76.md): synthetic questions checked by humans.
- [Day 148: Distillation & small models](../../days/day148_day154/day148.md): use a strong model to label training data.

Next: [Traditional Data Synthesis Techniques](ch08_2_2_traditional_data_synthesis_techniques.md)

# 4.1 Evaluation Criteria

[Book index](../../ai_engineering_book.md) · Previous: [Chapter 3 Summary](../ch03/ch03_6_summary.md) · Next: [Domain-Specific Capability](ch04_1_1_domain_specific_capability.md)

Study notes in my own words, following the structure of *AI Engineering* by Chip Huyen. Verify details against the book.

## The big idea

Chapter 3 covered *how* to measure outputs. This chapter covers *what* to measure and *how to organize it* for a real application. The starting point is to decide the **criteria**: the specific qualities your application needs. Without criteria, evaluation becomes a pile of metrics nobody can act on.

A useful framing: evaluation is how you reduce the risk of a bad launch, and it also reveals **opportunities** (where a cheaper model or a simpler design is good enough). Start from what could go wrong for your users and your business.

## Four families of criteria

| Family | Question | Note |
|--------|----------|------|
| [Domain-specific capability](ch04_1_1_domain_specific_capability.md) | Does the model know and do what this domain requires? | Knowledge and skills specific to your field |
| [Generation capability](ch04_1_2_generation_capability.md) | Is the generated content fluent, coherent, truthful, and safe? | Quality of open-ended output |
| [Instruction-following capability](ch04_1_3_instruction_following_capability.md) | Does it do exactly what was asked, in the requested format? | Constraints, formats, roles |
| [Cost and latency](ch04_1_4_cost_and_latency.md) | Is it fast and cheap enough at your scale? | Practical constraints that can decide the whole design |

Most applications need a mix, with different weights. A legal-drafting tool leans on domain capability and factual consistency; a voice assistant leans on latency; a data-extraction pipeline leans on instruction following and cost.

## Turning criteria into a decision

1. **List the criteria that matter** for your use case, and drop generic ones that do not.
2. **Mark hard constraints** (must pass, such as safety rules or a latency ceiling) versus **soft goals** (better is nicer, such as tone).
3. **Define how each is measured**, using the methods from [Chapter 3](../ch03/ch03_1_challenges_of_evaluating_foundation_models.md).
4. **Set thresholds and weights** tied to business outcomes (see [Setting Expectations](../ch01/ch01_6_2_setting_expectations.md)).
5. **Revisit** as users and requirements change.

## Common mistakes

- Using a standard list ("helpfulness, coherence, fluency") that does not reflect what could actually fail in your product.
- Measuring only quality and discovering cost or latency problems after the design is fixed.
- Treating all criteria as equally important.

## Self-check questions

1. Name the four families of criteria.
2. Pick an application and say which family matters most and why.
3. What is the difference between a hard constraint and a soft goal?

## Hands-on tie-in with this roadmap

- [Day 154: Eval-first plan](../../days/day148_day154/day154.md): define the golden dataset, metrics, and thresholds before building.

Next: [Domain-Specific Capability](ch04_1_1_domain_specific_capability.md)

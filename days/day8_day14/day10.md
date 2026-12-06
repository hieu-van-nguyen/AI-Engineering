# Day 10: Tokenization

[Roadmap](../../README.md) · Previous: [Day 9](day9.md) · Next: [Day 11](day11.md)

**Focus:** Tokenization
**Time box:** ~1.5–2 hrs
**Deliverable:** notebook showing token counts for text, code, JSON, non-English

## Goal

Understand how text becomes tokens, and why token count (not word count) drives cost, latency, and context limits.

## Checklist

### 1. Setup (~10 min)

- [ ] `uv add tiktoken transformers` (or `tokenizers`). Use the approved package mirror if required.
- [ ] Create `m1-foundations/day10_tokenization.ipynb`.
- [ ] Note: tokenizers differ by model family. Counts from `tiktoken` are exact only for OpenAI models; for other providers use their token-counting endpoint/tool (check current docs) or treat tiktoken as an estimate.

### 2. Explore a tokenizer (~30 min)

- [ ] Encode and decode a short sentence; print token IDs and the string for each token.
- [ ] Try: a common word, a rare word, a misspelled word, a number, a long number, an emoji, and leading-space variants (`"hello"` vs `" hello"`).
- [ ] Write 3 observations in a markdown cell (e.g., why spaces are part of tokens, how rare words split into pieces).
- [ ] Read the short explanation of Byte-Pair Encoding (BPE) from the Hugging Face *LLM Course* and summarize it in 3 sentences.

### 3. Main deliverable: token counts across content types (~40 min)

Prepare roughly the same amount of content (about 200 words / 1 KB) in each format and compute tokens, characters, and tokens per word/char:

- [ ] Plain English prose
- [ ] Python code
- [ ] JSON (pretty-printed vs minified; same data)
- [ ] A non-English text (e.g., Spanish, Hindi, or Chinese)
- [ ] Optional: a table in Markdown vs CSV

- [ ] Put results in a DataFrame and plot a bar chart of tokens per 1,000 characters.
- [ ] Write 4 takeaways (e.g., minified JSON saves tokens, non-English can cost more).

### 4. Cost and context impact (~20 min)

- [ ] Using current published prices (record the date), compute the cost of 1,000 calls with 2,000 input / 500 output tokens.
- [ ] Compute how many pages of text fit in a 128k-token context window.
- [ ] Compute what happens to cost if you trim a prompt by 30%.
- [ ] Add a small function `estimate_cost(input_tokens, output_tokens, price_in, price_out)` and test it.

### 5. Wrap-up (~10 min)

- [ ] Add a `count_tokens(text)` helper to `m1-foundations/llm_utils.py` for reuse later (document that it's an estimate for non-OpenAI models).
- [ ] Journal entry.

## Definition of Done

- [ ] Notebook shows token counts for at least 4 content types with a comparison chart.
- [ ] Cost calculation done and recorded with price date.
- [ ] You can explain why minified JSON or shorter prompts reduce cost and latency.
- [ ] `count_tokens` helper exists.

Next: [Day 11: Prompting basics](day11.md)

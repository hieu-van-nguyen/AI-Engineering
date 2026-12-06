# Day 47: Attention

[Roadmap](../../README.md) · Previous: [Day 46](day46.md) · Next: [Day 48](day48.md)

**Focus:** Attention
**Time box:** ~2 hrs
**Deliverable:** single-head attention implemented in PyTorch with shape comments

## Goal

Implement self-attention yourself so the transformer stops being a black box.

## Checklist

### Read/watch (~35 min)

- [ ] Watch Karpathy's *Let's build GPT* sections on self-attention, or 3Blue1Brown's transformer/attention chapters (search for current versions).
- [ ] In `notes/attention.md`, explain queries, keys, values, scaled dot-product, softmax over the sequence, and causal masking.

### Implement (~55 min)

- [ ] In `m2-ml-dl/attention.py`, write a single-head `SelfAttention(d_model, d_head)` as an `nn.Module` with linear layers for Q, K, V.
- [ ] Add a comment with the tensor shape after every line (for example `# (B, T, d_head)`).
- [ ] Compute `scores = Q @ K.transpose(-2, -1) / sqrt(d_head)`, apply an optional causal mask with `-inf` above the diagonal, softmax, then multiply by V.
- [ ] Return the output and the attention weights for inspection.

### Verify (~25 min)

- [ ] Tests: output shape is `(B, T, d_head)`; each attention row sums to 1; with a causal mask, position `t` has zero weight on future positions; changing a future token does not change earlier outputs.
- [ ] Compare your output to `torch.nn.functional.scaled_dot_product_attention` using the same Q, K, V (`torch.allclose`).
- [ ] Plot an attention heatmap for a short sentence with random weights and explain why it looks unstructured.

## Definition of Done

- [ ] Single-head attention with shape comments passes shape, masking, and PyTorch-equivalence tests.
- [ ] `notes/attention.md` explains Q/K/V and the mask in your own words.

## Gotchas

- Scaling by `sqrt(d_head)` keeps softmax from saturating; try removing it and look at the weights.
- Mask before softmax, not after.

Next: [Day 48: Transformer block](day48.md)

---
name: perplexity-evaluation
description: Implement or audit causal language model perplexity, sliding-window target accounting and token-weighted negative log-likelihood.
---

# Perplexity evaluation

Use one deterministic token sequence, same tokenizer revision, corpus selection and context/stride across configurations. Record token count and a stable digest of the sequence. Prefer the full fixed test corpus; label smoke subsets separately.

For targets with available context, PPL = exp(sum of target negative log-likelihoods / number of scored targets). Aggregate NLL sums, not window PPLs or unweighted means of window losses.

When using windows, score each intended global target index once and only once. The first token without context is excluded unless an explicit common BOS protocol supplies context. A target at local index j >= 1 uses logits at j-1; overlapping prefix tokens are context, not repeated targets. If relying on built-in causal loss, count labels after the causal shift and ignore mask, not a blanket subtraction of one per window. Handle final short windows. Choose stride < context length when necessary to preserve context at boundaries.

Use eval/inference mode, avoid unneeded KV cache for this workload, and compute NLL with stable precision (e.g. FP32 log-softmax/cross-entropy; include its GPU allocation in the common evaluation workload). Preserve summed NLL and scored count. Do not mix tokenizers or differing target sets in a PPL comparison.

Verification: use tiny deterministic fixtures to check target-index coverage (including short/exact/overlap/tail cases), no duplicates, causal alignment, aggregation against an independent reference, and equal target count across modes. See [perplexity source](../../../docs/sources.md).

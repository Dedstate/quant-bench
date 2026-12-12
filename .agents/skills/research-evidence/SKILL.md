---
name: research-evidence
description: Validate experiment comparability, aggregate raw metrics, and prepare evidence-backed Russian research reports and figures.
---

# Research evidence

Treat raw machine-readable run records as evidence; regenerate tables/figures from them. Before combining records, verify common model/tokenizer/data revisions, token digest, evaluation protocol and target count, hardware and software; reject smoke, failed and incompatible runs. Quantization mode and intentional dtype/config differences are the independent variable.

Report per-mode loaded and peak GPU memory (labeled accounting method), PPL, savings for both memory measures and PPL change against baseline. Preserve sum NLL/count to independently recompute PPL. Lower PPL is better on this fixed tokenized corpus; negative delta is possible. Distinguish theoretical weight storage from measured GPU allocation. Produce readable plots with units and an explicit FP16/BF16 baseline.

Write Russian report using the structure and acceptance criteria in [GOALS.md](../../../GOALS.md). Cite primary sources from [source router](../../../docs/sources.md); explain mixed precision, metadata, allocator limitations and scope of conclusions. Neither the INT8 nor QLoRA paper guarantees the same result for this model/corpus. Claims must trace to raw artifacts; no invented metrics or claims of course acceptance. If any mode is missing, mark the report incomplete and state what remains to run. The report may include a concise defense explanation if requested; prioritize the required report first.

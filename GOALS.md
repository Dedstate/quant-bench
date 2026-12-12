# Research contract

## Outcome

Implement and execute a reproducible inference experiment: **16-bit vs 8-bit vs 4-bit quantization**. Quantify how representation affects GPU memory and language-model quality; produce a Russian academic report suitable for submission and defense.

## Scope and defaults

- Same pretrained causal LM in three modes: FP16 or BF16 baseline, LLM.int8(), NF4. Use PyTorch, Transformers and bitsandbytes.
- Suggested model: `Qwen/Qwen2.5-1.5B` (base); suggested evaluation: `Salesforce/wikitext`, `wikitext-2-raw-v1`, `test`. Adapt defaults only with a documented reason. Prefer the full test split; justify any fixed subset and use it in all modes.
- Keep model/tokenizer revisions, corpus/tokenization, evaluation protocol and hardware identical; no CPU/disk offload. Keep non-quantized and compute precision comparable where supported; record exceptions. Record NF4 double quantization choice and INT8 threshold. No training or fine-tuning.
- Primary metrics: allocated GPU memory after loading, peak allocated GPU memory during a defined inference workload, perplexity. Report savings and PPL changes against baseline; label memory accounting precisely. Throughput is optional, not a completion requirement.

## Acceptance evidence

1. Small runnable implementation and reproducible commands; a resolved dependency/environment record and test evidence for target counting, NLL aggregation and comparison validity.
2. Three real comparable GPU runs, quantization verified, with raw machine-readable metrics and provenance (model/data revisions, token sequence identity, evaluation settings, hardware, software, method and run status).
3. Generated comparison table and figures for memory and perplexity; relative changes derived from raw results.
4. Russian report: objective, background (INT8 and NF4), methodology, equipment, actual results, figures, interpretation, limitations, conclusion and primary sources. Respect any official course template if supplied. No invented institutional details or claims of acceptance.

The report must address both precision → memory and precision → quality, including why nominal bit ratios need not match physical allocation. Do not infer universal performance or quality guarantees from one model/corpus.

## Blocked completion

If compatible GPU, disk, network or dependencies are unavailable, finish and test accessible components and deliver a runnable GPU notebook (e.g. Colab) or equivalent minimal handoff, with automatic results/report generation and exact remaining actions. Clearly mark missing measurements and do not call the project experimentally complete. No paid resources without user approval.

## Course context

User-provided assignment: compare one pretrained model in FP16/BF16, 8-bit and 4-bit NF4; measure GPU memory and perplexity or task metric; no training. The course announcement says defenses start 30.11 and admission requires an **accepted** report, not merely a submitted one. Year, individual defense date and report format/rubric have not been supplied; do not invent them.

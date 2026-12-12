# Research and implementation references

| Need | Source |
| --- | --- |
| Quantized loading and module types | [Transformers v4.57.0 bitsandbytes](https://huggingface.co/docs/transformers/v4.57.0/en/quantization/bitsandbytes) — assignment-provided version; match actual installed API |
| Backend compatibility | [bitsandbytes installation](https://huggingface.co/docs/bitsandbytes/main/en/installation) |
| PyTorch runtime selection | [PyTorch installation selector](https://pytorch.org/get-started/locally/) |
| PPL, fixed context, overlapping windows | [Transformers perplexity](https://huggingface.co/docs/transformers/en/perplexity) |
| CUDA allocation semantics | [PyTorch CUDA notes](https://docs.pytorch.org/docs/stable/notes/cuda.html), [peak allocated](https://docs.pytorch.org/docs/stable/generated/torch.cuda.memory.max_memory_allocated.html), [peak reserved](https://docs.pytorch.org/docs/stable/generated/torch.cuda.memory.max_memory_reserved.html) |
| Preferred model and corpus | [Qwen base model card](https://huggingface.co/Qwen/Qwen2.5-1.5B), [WikiText dataset card](https://huggingface.co/datasets/Salesforce/wikitext) |
| INT8 scientific background | Dettmers et al. (2022), [LLM.int8()](https://arxiv.org/abs/2208.07339) |
| NF4 scientific background | Dettmers et al. (2023), [QLoRA](https://arxiv.org/abs/2305.14314) — NF4 is relevant; adapter training is out of scope |

## Repository and documentation

- [Cookiecutter Reproducible Science](https://github.com/mkrapp/cookiecutter-reproducible-science) — project layout, with publication tooling in scripts and Typst sources in reports/paper.
- [Papers with Code README template](https://github.com/paperswithcode/releasing-research-code/blob/master/templates/README.md) — section order adapted to inference-only evaluation.

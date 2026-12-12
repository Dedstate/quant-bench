# Source router

Checked 2026-12-12. These are primary references for the contract and skills, not a requirement to browse before every edit. Local skill guidance is sufficient for initial work without network; consult the appropriate versioned API docs when resolving implementation details. Do not treat statements from papers as results of this project.

## Research and implementation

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

## Harness and environment

- [AGENTS.md discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [Build skills and repository locations](https://learn.chatgpt.com/docs/build-skills)
- [Agent Skills specification](https://agentskills.io/specification)
- [Current Cloud environments](https://learn.chatgpt.com/docs/environments/cloud-environments)
- [Legacy Cloud environments](https://learn.chatgpt.com/docs/environments/cloud-environment) and [Legacy internet access](https://learn.chatgpt.com/docs/cloud/internet-access)
- [OpenAI: Rethinking skills and prompts](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)
- [OpenAI: Iterating Development Workflows](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex)
- [OpenAI: Using Goals](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex)
- [OpenAI: Testing Agent Skills Systematically](https://developers.openai.com/blog/eval-skills)
- [Reported Cloud discovery issue #52266](https://github.com/openai/codex/issues/52266) — user reports, not a confirmed root cause or proof every Cloud environment is affected.

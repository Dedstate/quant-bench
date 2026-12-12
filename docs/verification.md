# Starter verification

Scope: repository harness only; no model training, quantized inference or Cloud host execution is claimed.

## Executed checks — 2026-12-12

- `python -m unittest discover -s tests -v`: 9 tests passed. Checks required files, minimal skill metadata, fallback routes, relative Markdown links and diagnostic behavior (mocked success, missing dependency/command, invalid output and exit-code cases).
- Independent YAML parsing with PyYAML: all four skill frontmatters parsed; name matches directory and description meets the length constraint. PyYAML is not a starter runtime dependency.
- `python scripts/preflight.py`: exit 0, valid JSON. Actual preparation host: Python 3.13.5, Linux x86_64, PyTorch 2.10.0+cpu, no `nvidia-smi`, CUDA unavailable. Transformers, accelerate, bitsandbytes and datasets were absent. This is the preparation host, not the user's Cloud environment.
- `python scripts/preflight.py --require-cuda`: exit 2, correctly reports the CPU-only blocker.
- Clean Git staging/checkout, archive extraction and starter test re-run: checked during packaging.

## Design review

- `AGENTS.md` is the only automatically loaded instruction file; it routes to goal, status and task-specific skills without requiring all documents every turn. `GOALS.md` and `STATUS.md` are repository conventions, not special Codex discovery mechanisms.
- Four skill descriptions have distinct trigger domains (loading, PPL, memory, evidence). Each uses the standard `.agents/skills/<name>/SKILL.md` location. No user-global install, plugin, MCP, or undocumented Cloud configuration is required for file-based access.
- Source review: official Codex discovery/Cloud docs, Agent Skills specification, GPT-6 Astra guidance, Transformers quantization/PPL, bitsandbytes installation, PyTorch CUDA semantics and primary INT8/NF4 papers. See [sources.md](sources.md).
- Live Cloud skill registration and implicit trigger quality remain untested. The read-only smoke prompt in [environment.md](environment.md) distinguishes native discovery from direct file access. Static tests do not constitute behavioral agent evals.
- Dependencies for the research runtime are candidate requirements, not a verified lock. CUDA kernel compatibility, model/data downloads, full PPL and VRAM runs remain for the implementation task and target GPU. No actual experiment results or accepted report are claimed.

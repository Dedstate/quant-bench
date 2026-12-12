# Repository guidance

This is an academic inference-only comparison of FP16/BF16, LLM.int8() and NF4. [GOALS.md](GOALS.md) owns the research contract; [STATUS.md](STATUS.md) records durable progress and blockers. Consult them when starting or resuming substantive project work, not for unrelated small edits.

## Context routing

Use the relevant repository skill when working on the corresponding workflow. If native skill discovery is unavailable, read its SKILL.md directly from the selected checkout; do not load unrelated skills.

| Task | Skill |
| --- | --- |
| Model loading, quantization or GPU compatibility | [quantization-setup](.agents/skills/quantization-setup/SKILL.md) |
| Perplexity implementation or correctness review | [perplexity-evaluation](.agents/skills/perplexity-evaluation/SKILL.md) |
| VRAM instrumentation or comparison | [gpu-memory-benchmark](.agents/skills/gpu-memory-benchmark/SKILL.md) |
| Results aggregation, report or defense claims | [research-evidence](.agents/skills/research-evidence/SKILL.md) |
| Scientific manuscript, evidence-to-prose | [paper-writing](.agents/skills/paper-writing/SKILL.md) |
| Scientific and structural manuscript review | [paper-review](.agents/skills/paper-review/SKILL.md) |
| Russian-language manuscript copyediting | [humanizer-ru](.agents/skills/humanizer-ru/SKILL.md) |
| Publication policy or requirements, when relevant | [paper-policy](.agents/skills/paper-policy/SKILL.md) |
| Scientific figures and tables, when requested | [paper-figures-tables](.agents/skills/paper-figures-tables/SKILL.md) |

Use [docs/sources.md](docs/sources.md) for primary references and [docs/environment.md](docs/environment.md) for setup or GPU blockers. No need to read them for every edit.

## Manuscript scope

- Use `research-evidence` to validate actual full-run records before final Results; use the upstream writing/review skills for the Russian manuscript. GOALS.md and supplied course requirements define scope; do not expand the frozen experiment or invent novelty to satisfy generic publication guidance.
- Invoke `humanizer-ru` only for requested manuscript copyediting, in its `academic` genre; findings are editorial suggestions, not authorship or quality scores. Preserve terminology, equations, citations, measured values and scientific qualifications; revalidate after edits. Do not use it to conceal AI assistance.
- Keep content review separate from typesetting; for publication typesetting and scientific figure design, follow [Publication Design Specification](docs/publication-design.md). It and Typst take precedence over generic upstream formatting preferences, subject to supplied institutional requirements. No manuscript creation during a harness-only task. See [upstream pins](docs/third-party/writing-skills.json).

## Working agreements

- Keep implementation small and understandable; no training, offloading or paid compute. Prefer existing code over duplicate notebook implementations.
- Real measurements, smoke runs and theoretical estimates are distinct. Never synthesize missing evidence or combine incompatible runs.
- Local tests and disposable fixtures may be run and repaired without further approval. Verify changed behavior; do not claim tests or experiments passed without execution.
- Preserve raw experiment evidence, document exact reproduction commands and update STATUS.md after material progress or blockers. Do not copy entire session histories.
- Starter checks (no external dependencies): `python -m unittest discover -s tests -v`. Use `python scripts/preflight.py` when diagnosing execution capability. Add project-specific checks and document them in README as implementation evolves.

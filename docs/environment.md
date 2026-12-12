# Runtime setup and Cloud handoff

## Capability split

The original starter checks use Python 3.10+ and its standard library. See README.md for the implemented workflow and dependency versions. Run its tests and `python scripts/preflight.py` first. The research runtime requires a compatible NVIDIA GPU, CUDA-enabled PyTorch, bitsandbytes with both INT8 and NF4 support, and sufficient RAM/disk/VRAM. A CUDA visibility probe alone does not establish quantized kernel compatibility.

Current Cloud documentation lists CPU/RAM/disk resources but does not promise a GPU. Do not install gigabytes of CUDA wheels or model weights into a constrained CPU-only VM just to prove a known blocker. On CPU, implement and test the pure evaluation/aggregation logic with small fixtures; leave real VRAM measurement to a GPU runtime.

## Current Codex Cloud / Legacy

For current Cloud, configure the selected GitHub repository under Codex Cloud environments, test setup and publish/republish it. For Legacy, configure the setup script in the Legacy environment settings; setup has network access while the agent phase may not. A minimal setup command for this starter is `python -m unittest discover -s tests -v` from the checkout. No privileged setup or automatic model download is needed.

The current Cloud guide states that repo skills are available; an open issue reports missing native registration in some managed tasks. The root AGENTS.md provides a file-based fallback. If the task starts above the checkout, locate the selected Git root, read its AGENTS.md explicitly and run commands there. The fallback is not proof of native registration.

Network: allow only required destinations for package/model retrieval. Hugging Face model storage can redirect to additional hosts; inspect actual failures and allow the necessary destinations rather than broadly disabling controls. No secrets are needed for the proposed public model/data.

## GPU execution (local GPU or Colab)

Select a compatible NVIDIA runtime (T4 or better is a reasonable starting point, not a guarantee of available VRAM). Clone the same committed repository. Run `python scripts/preflight.py --require-cuda`. If PyTorch is not already suitable, choose the installation command for the actual platform and CUDA support using the official PyTorch selector. In Colab, avoid replacing a working CUDA PyTorch build without a compatibility reason.

Resolve/install the candidate dependencies from `requirements-experiment.in` using the selected Python environment. Check imports, actual bitsandbytes kernel execution and `python -m pip check`; record exact versions after verification (a platform-specific lock or environment snapshot). Match Transformers API calls to the installed version; the supplied assignment references v4.57.0 documentation, not a mandatory lock. Cache only the model and dataset actually needed. Execute short smoke runs for all three modes before full evaluation. The future implementation must expose exact experiment and analysis commands in README.

## Read-only discovery smoke prompt

In a fresh task, ask:

> Do not edit files. Identify the selected checkout and whether its AGENTS.md was automatically supplied or manually read. List the repository skills advertised in your native catalog, separately from SKILL.md files visible on disk. For a perplexity audit, identify the relevant skill and whether you can natively invoke it or must read it directly. Run the starter tests and preflight; report observed outputs and uncertainty. Do not claim native discovery just because files exist.

Use this once to check the actual host, not as a mandatory ritual for every task. See [sources.md](sources.md) for official setup and compatibility references.

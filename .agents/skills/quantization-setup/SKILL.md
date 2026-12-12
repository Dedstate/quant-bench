---
name: quantization-setup
description: Configure or debug FP16/BF16, LLM.int8() and NF4 model loading; verify real quantized modules and backend compatibility.
---

# Quantization setup

Use the same pretrained checkpoint and tokenizer revision for all modes. Choose baseline dtype compatible with the target GPU and record the choice. Keep non-quantized dtype and NF4 compute dtype aligned with baseline where feasible.

- Baseline: no quantization configuration; explicitly select FP16 or BF16.
- INT8: `BitsAndBytesConfig(load_in_8bit=True)`. Record threshold; default 6.0 is a starting point. Disable CPU offload.
- NF4: `BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", ...)`. Explicitly record compute dtype and double quantization; prefer disabling double quantization unless justified.
- Place the model on one GPU with no CPU/disk offload. Check device map and actual parameter/buffer placement; account for tied weights and quantization state where relevant. Do not assume that `device_map="auto"` guarantees GPU-only execution.
- Verify `Linear8bitLt` or `Linear4bit` module counts/types and effective quantization configuration, including NF4 format; baseline must not contain quantized layers. Run a small inference on each mode before trusting the setup.

Do not infer exact physical memory from weight bit count. INT8 can preserve higher-precision outlier operations; NF4 stores quantized weights, not necessarily four-bit arithmetic. NF4 does not require LoRA training.

If CUDA is absent or kernels fail, preserve the error and prepare the GPU handoff instead of silently substituting CPU. For API and compatibility, see [source router](../../../docs/sources.md) and [runtime setup](../../../docs/environment.md).

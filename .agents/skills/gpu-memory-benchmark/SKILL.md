---
name: gpu-memory-benchmark
description: Design or audit GPU memory measurements for quantized inference, including process isolation, allocator metrics and peak boundaries.
---

# GPU memory benchmark

Use one physical GPU and a fresh process for each configuration, with matched software and evaluation workload. No offloading. Record the GPU model, device, memory capacity, software and protocol. Keep warm-up and cache behavior consistent; define exactly what is included.

Measure at least:
- After model loading and CUDA synchronization: `torch.cuda.memory_allocated(device)` (live tensor allocation tracked by PyTorch).
- Inference peak: synchronize, reset peak statistics immediately before the defined evaluation phase, run the common workload, synchronize and read `torch.cuda.max_memory_allocated(device)`. The peak includes already-live model memory, not just incremental activation memory.

Record reserved memory separately if useful; it includes allocator-managed cached memory and is not equivalent to allocated memory. Optional NVML process measurements are different from allocator counters; a sampled peak is a lower bound on the actual continuous peak. Do not use total device use as process memory, or model footprint as total GPU consumption. Note that allocator metrics may omit non-PyTorch allocations.

Store raw bytes; convert to MiB/GiB for presentation. Compute savings separately for comparable load and peak metrics: 100*(baseline - mode)/baseline; allow negative savings. Keep failed/OOM runs distinct from successful measurements. Use theoretical N*b/8 only as a separate idealized comparison; account for unquantized components and metadata in interpretation.

If measuring time, synchronize and state the actual workload and token denominator; do not confuse evaluation with autoregressive generation. Refer to [CUDA documentation](../../../docs/sources.md).

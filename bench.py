"""One suite per directory, one fresh interpreter per measurement."""

import argparse
import hashlib
import json
import math
import platform
import subprocess
import sys
import traceback
from pathlib import Path

MODEL = "Qwen/Qwen2.5-1.5B"
DATA = "Salesforce/wikitext"
MODES = ("FP16", "INT8", "NF4")
CONTEXT, STRIDE = 512, 256
PROTOCOL = {
    "model": MODEL,
    "dataset": DATA,
    "subset": "wikitext-2-raw-v1",
    "split": "test",
    "join": "\n\n",
    "special_tokens": False,
    "context": CONTEXT,
    "stride": STRIDE,
    "batch": 1,
    "cache": False,
    "warmup": 1,
    "dtype": "float16",
    "attention": "sdpa",
    "sdpa_backend": "math",
    "fp16_reduced_precision_reduction": False,
    "loss": "FP32 CE sum",
    "memory": "torch.cuda allocated bytes",
    "seed": 0,
}


def windows(n, context=CONTEXT, stride=STRIDE):
    if n < 2 or not 0 < stride < context:
        raise ValueError("Invalid sequence or stride")
    first = 1
    for start in range(0, n, stride):
        stop = min(start + context, n)
        yield start, first, stop
        if stop == n:
            break
        first = stop


def trace_failure(model, x):
    """Replay only the failed window, outside any publishable measurement."""
    import torch

    handles = []

    def check(name):
        def hook(module, inputs, output):
            tensor = output[0] if isinstance(output, tuple) else output
            if isinstance(tensor, torch.Tensor) and not torch.isfinite(tensor).all():
                raise FloatingPointError(f"{name} ({tensor.dtype})")

        return hook

    try:
        for name, module in model.named_modules():
            if name:
                handles.append(module.register_forward_hook(check(name)))
        model(x[None], use_cache=False)
        return "all module outputs finite on replay"
    except FloatingPointError as exc:
        return f"first nonfinite module output: {exc}"
    except (RuntimeError, ValueError, TypeError) as exc:
        return f"replay failed: {exc}"
    finally:
        for handle in handles:
            handle.remove()


def evaluate(model, ids, *, phase="evaluation", diagnostic=None):
    import torch
    from torch.nn.attention import SDPBackend, sdpa_kernel

    total = count = 0
    # Math SDPA keeps QK and softmax intermediates in FP32 for FP16 inputs.
    with torch.inference_mode(), sdpa_kernel(SDPBackend.MATH):
        for index, (start, first, stop) in enumerate(windows(len(ids))):
            x = ids[start:stop].to(model.device)
            logits = model(x[None], use_cache=False).logits[0, first - start - 1 : -1]
            targets = x[first - start :]
            if (
                first != count + 1
                or len(logits) != len(targets)
                or len(targets) != stop - first
            ):
                raise ValueError(
                    f"{phase} coverage window={index} first={first} expected_first={count + 1} logits={len(logits)} targets={len(targets)} expected={stop - first}"
                )
            loss = torch.nn.functional.cross_entropy(
                logits.float(), targets, reduction="sum"
            ).item()
            if not math.isfinite(loss):
                info = {
                    "phase": phase,
                    "window": index,
                    "start": start,
                    "stop": stop,
                    "first_target": first,
                    "targets": len(targets),
                    "scored_before": count,
                    "expected_total": len(ids) - 1,
                    "nll": str(loss),
                    "dtype": str(logits.dtype),
                    "nan_logits": int(logits.isnan().sum()),
                    "inf_logits": int(logits.isinf().sum()),
                }
                if diagnostic is not None:
                    diagnostic["numerical_error"] = info
                del logits
                info["replay"] = trace_failure(model, x)
                raise FloatingPointError(f"Nonfinite NLL: {info}")
            total += loss
            count += targets.numel()
            del logits, targets, x
    if count != len(ids) - 1:
        raise ValueError(f"{phase} coverage scored={count} expected={len(ids) - 1}")
    return {"nll": total, "targets": count, "ppl": math.exp(total / count)}


def probe_eager(model, ids):
    """Isolate the old backend on the same weights after FP16 smoke metrics."""
    probe = {}
    try:
        model.set_attn_implementation("eager")
        probe.update(evaluate(model, ids, phase="eager_probe", diagnostic=probe))
    except FloatingPointError:
        pass
    finally:
        model.set_attn_implementation("sdpa")
    return probe


def configuration(mode):
    from transformers import BitsAndBytesConfig

    if mode == "INT8":
        return BitsAndBytesConfig(
            load_in_8bit=True,
            llm_int8_threshold=6.0,
            llm_int8_enable_fp32_cpu_offload=False,
        )
    if mode == "NF4":
        return BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype="float16",
            bnb_4bit_use_double_quant=False,
        )


def verify(model, mode):
    import bitsandbytes as bnb
    import torch

    device = torch.device("cuda:0")
    placement = model.hf_device_map
    if not placement or any(str(v) not in ("0", "cuda:0") for v in placement.values()):
        raise ValueError("Offload detected")
    for t in (*model.parameters(), *model.buffers()):
        if t.device != device or (
            isinstance(t, torch.nn.Parameter)
            and t.is_floating_point()
            and t.dtype != torch.float16
        ):
            raise ValueError(f"Unexpected tensor {t.device} {t.dtype}")
    eight = [m for m in model.modules() if isinstance(m, bnb.nn.Linear8bitLt)]
    four = [m for m in model.modules() if isinstance(m, bnb.nn.Linear4bit)]
    expected = 7 * model.config.num_hidden_layers  # q,k,v,o,gate,up,down
    if (len(eight), len(four)) != (
        expected if mode == "INT8" else 0,
        expected if mode == "NF4" else 0,
    ):
        raise ValueError("Wrong number of quantized Qwen projections")
    for m in eight:
        if (
            m.weight.dtype != torch.int8
            or m.state.threshold != 6
            or m.state.has_fp16_weights
        ):
            raise ValueError("Invalid INT8 state")
        scale = m.state.SCB if m.state.SCB is not None else m.weight.SCB
        if scale is None or scale.device != device:
            raise ValueError("Missing GPU scales")
    for m in four:
        state = m.weight.quant_state
        if (
            m.weight.dtype != torch.uint8
            or state.quant_type != "nf4"
            or state.nested
            or m.compute_dtype != torch.float16
            or state.absmax.device != device
            or state.code.device != device
        ):
            raise ValueError("Invalid NF4 state")
    return {
        "int8": len(eight),
        "nf4": len(four),
        "device_map": {k: str(v) for k, v in placement.items()},
        "threshold": 6 if eight else None,
        "double_quant": False if four else None,
        "compute": "float16" if four else None,
    }


def measure(record):
    import torch
    from datasets import load_dataset
    from transformers import AutoModelForCausalLM, AutoTokenizer

    common = record["common"]
    mode = record["mode"]
    torch.backends.cuda.matmul.allow_fp16_reduced_precision_reduction = False
    torch.backends.cuda.allow_fp16_bf16_reduction_math_sdp(False)
    torch.manual_seed(0)
    gpu = torch.cuda.get_device_properties(0)
    common.update(
        gpu=gpu.name,
        uuid=str(gpu.uuid),
        capacity=gpu.total_memory,
        capability=[gpu.major, gpu.minor],
        cuda=torch.version.cuda,
        driver=subprocess.check_output(
            ["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
            text=True,
        ).strip(),
        python=platform.python_version(),
        platform=platform.platform(),
    )
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=common["model_sha"])
    data = load_dataset(
        DATA, PROTOCOL["subset"], split="test", revision=common["data_sha"]
    )
    tokens = tokenizer("\n\n".join(data["text"]), add_special_tokens=False)["input_ids"]
    if common["stage"] == "smoke":
        tokens = tokens[:768]
    ids = torch.tensor(tokens, dtype=torch.long)
    common.update(
        tokens=len(ids),
        token_sha256=hashlib.sha256(json.dumps(tokens).encode()).hexdigest(),
    )
    options = {}
    if mode != "FP16":
        options["quantization_config"] = configuration(mode)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL,
        revision=common["model_sha"],
        device_map={"": 0},
        dtype=torch.float16,
        attn_implementation=PROTOCOL["attention"],
        **options,
    ).eval()
    torch.cuda.synchronize()
    record["loaded"] = torch.cuda.memory_allocated(0)
    if model.config._attn_implementation != PROTOCOL["attention"]:
        raise RuntimeError("Unexpected attention implementation")
    record["warmup"] = evaluate(model, ids[:CONTEXT], phase="warmup", diagnostic=record)
    record["verified"] = verify(model, mode)
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats(0)
    record.update(evaluate(model, ids, diagnostic=record))
    torch.cuda.synchronize()
    record["peak"] = torch.cuda.max_memory_allocated(0)
    if common["stage"] == "smoke" and mode == "FP16":
        record["eager_probe"] = probe_eager(model, ids[:CONTEXT])
        print("FP16 backend check", record["warmup"], record["eager_probe"], flush=True)
    record["status"] = "ok"


def worker(root, stage, mode):
    common = json.loads((root / "manifest.json").read_text())
    common.update(stage=stage)
    record = {"common": common, "mode": mode, "status": "failed"}
    try:
        measure(record)
    except Exception as exc:
        record["error"] = traceback.format_exc()
        if isinstance(exc, MemoryError) or "out of memory" in str(exc).lower():
            record["status"] = "oom"
        raise
    finally:
        (root / f"{stage}-{mode}.json").write_text(json.dumps(record, indent=2))


def suite(root, replay):
    import torch
    from huggingface_hub import HfApi

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA required")
    root.mkdir(parents=True, exist_ok=False)
    freeze = subprocess.check_output([sys.executable, "-m", "pip", "freeze"], text=True)
    (root / "packages.txt").write_text(freeze)
    previous = json.loads(replay.read_text()) if replay else {}
    manifest = dict(
        PROTOCOL,
        model_sha=previous.get("model_sha") or HfApi().model_info(MODEL).sha,
        data_sha=previous.get("data_sha") or HfApi().dataset_info(DATA).sha,
        software=freeze.splitlines(),
        code=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    )
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2))
    for stage in ("smoke", "full"):
        for mode in MODES:
            print(stage, mode, flush=True)
            subprocess.run(
                [sys.executable, __file__, str(root), "--worker", stage, mode],
                check=True,
            )
    from report import generate

    generate(root)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--worker", nargs=2, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        worker(args.directory, *args.worker)
    else:
        suite(args.directory, args.replay)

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
    "attention": "eager",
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


def evaluate(model, ids):
    import torch

    total = count = 0
    with torch.inference_mode():
        for start, first, stop in windows(len(ids)):
            x = ids[start:stop].to(model.device)
            logits = model(x[None], use_cache=False).logits[0, first - start - 1 : -1]
            targets = x[first - start :]
            total += torch.nn.functional.cross_entropy(
                logits.float(), targets, reduction="sum"
            ).item()
            count += targets.numel()
            del logits, targets, x
    if count != len(ids) - 1 or not math.isfinite(total):
        raise ValueError("Invalid NLL or coverage")
    return {"nll": total, "targets": count, "ppl": math.exp(total / count)}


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
        attn_implementation="eager",
        **options,
    ).eval()
    torch.cuda.synchronize()
    record["loaded"] = torch.cuda.memory_allocated(0)
    evaluate(model, ids[:CONTEXT])
    record["verified"] = verify(model, mode)
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats(0)
    record.update(evaluate(model, ids))
    torch.cuda.synchronize()
    record["peak"] = torch.cuda.max_memory_allocated(0)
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

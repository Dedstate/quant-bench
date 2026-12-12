import copy
import importlib.util
import json
import math
import tempfile
import unittest
from pathlib import Path

from src.bench import MODES, PROTOCOL, configuration, evaluate, windows
from src.report import compare, generate


def fixtures():
    common = dict(
        PROTOCOL,
        stage="full",
        tokens=11,
        model_sha="a",
        data_sha="b",
        gpu="test",
        uuid="id",
        driver="d",
        cuda="c",
        python="p",
        software=["x"],
        code="y",
        capacity=1,
        capability=[8, 0],
        platform="linux",
        token_sha256="hash",
    )
    return [
        {
            "common": common.copy(),
            "mode": m,
            "status": "ok",
            "targets": 10,
            "nll": 10 + i,
            "ppl": math.exp((10 + i) / 10),
            "loaded": 100 - i * 10,
            "peak": 200 + i * 10,
            "verified": {
                "int8": 196 if i == 1 else 0,
                "nf4": 196 if i == 2 else 0,
                "device_map": {"": "0"},
                "threshold": 6,
                "double_quant": False,
                "compute": "float16",
            },
        }
        for i, m in enumerate(MODES)
    ]


class BenchTests(unittest.TestCase):
    def test_coverage(self):
        for size in range(2, 15):
            for stride in range(1, size):
                for n in range(2, 40):
                    targets = []
                    for start, first, end in windows(n, size, stride):
                        self.assertTrue(start < first < end <= start + size)
                        targets.extend(range(first, end))
                    self.assertEqual(targets, list(range(1, n)))
        for args in [(1, 3, 1), (3, 3, 3), (4, 2, 0)]:
            with self.assertRaises(ValueError):
                list(windows(*args))

    def test_validity(self):
        records = fixtures()
        rows = compare(records)
        self.assertAlmostEqual(rows[1][2], 10)
        self.assertAlmostEqual(rows[2][4], -10)
        self.assertAlmostEqual(rows[1][-1], 100 * math.expm1(0.1))
        for key in records[0]["common"]:
            bad = copy.deepcopy(records)
            bad[1]["common"][key] = None
            with self.assertRaises(ValueError):
                compare(bad)
        for key, value in {
            "status": "oom",
            "targets": 9,
            "nll": 3,
            "ppl": 1,
            "peak": 0,
            "mode": "NF4",
        }.items():
            bad = copy.deepcopy(records)
            bad[1][key] = value
            with self.assertRaises(ValueError):
                compare(bad)
        records[1]["verified"]["int8"] = 0
        with self.assertRaises(ValueError):
            compare(records)
        for r in records:
            r["common"]["stage"] = "smoke"
        with self.assertRaises(ValueError):
            compare(records)

    @unittest.skipUnless(importlib.util.find_spec("matplotlib"), "requires matplotlib")
    def test_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for record in fixtures():
                (root / f"full-{record['mode']}.json").write_text(json.dumps(record))
            generate(root)
            text = (root / "report.md").read_text()
            self.assertNotIn("Нет данных", text)
            self.assertIn("|NF4|", text)
            for name in ("memory", "ppl"):
                self.assertTrue(
                    (root / f"{name}.png").read_bytes().startswith(b"\x89PNG")
                )

    @unittest.skipUnless(
        importlib.util.find_spec("transformers") and importlib.util.find_spec("torch"),
        "requires experiment dependencies",
    )
    def test_tiny_qwen(self):
        import torch
        from transformers import Qwen2Config, Qwen2ForCausalLM

        torch.manual_seed(7)
        torch.set_num_threads(1)
        model = Qwen2ForCausalLM(
            Qwen2Config(
                vocab_size=17,
                hidden_size=16,
                num_attention_heads=2,
                num_key_value_heads=1,
                num_hidden_layers=1,
                intermediate_size=32,
            )
        ).eval()
        ids = torch.randint(0, 17, (789,))
        result = evaluate(model, ids)
        losses = []
        with torch.no_grad():
            for start, end, offset in [(0, 512, 0), (256, 768, 255), (512, 789, 255)]:
                x = ids[start:end]
                scores = (
                    model(x[None], use_cache=False).logits[0].double().log_softmax(-1)
                )
                losses.extend(
                    -scores[i, x[i + 1]].item() for i in range(offset, len(x) - 1)
                )
        self.assertEqual(result["targets"], 788)
        self.assertAlmostEqual(result["nll"], sum(losses), delta=0.001)
        self.assertAlmostEqual(result["ppl"], math.exp(sum(losses) / 788), delta=0.0001)

    @unittest.skipUnless(
        importlib.util.find_spec("bitsandbytes"), "requires bitsandbytes"
    )
    def test_configs(self):
        self.assertIsNone(configuration("FP16"))
        self.assertTrue(configuration("INT8").load_in_8bit)
        self.assertEqual(configuration("NF4").bnb_4bit_quant_type, "nf4")

    @unittest.skipUnless(
        importlib.util.find_spec("transformers") and importlib.util.find_spec("torch"),
        "requires experiment dependencies",
    )
    def test_fp16_attention_overflow(self):
        import torch
        from transformers import Qwen2Config, Qwen2ForCausalLM

        from src.bench import probe_eager

        torch.set_num_threads(1)
        torch.manual_seed(7)
        model = (
            Qwen2ForCausalLM(
                Qwen2Config(
                    vocab_size=17,
                    hidden_size=16,
                    num_attention_heads=2,
                    num_key_value_heads=1,
                    num_hidden_layers=1,
                    intermediate_size=32,
                    attn_implementation=PROTOCOL["attention"],
                )
            )
            .eval()
            .half()
        )
        # At equal positions QK is about 8*100**2, above FP16 max before scaling.
        attn = model.model.layers[0].self_attn
        with torch.no_grad():
            attn.q_proj.bias.fill_(100)
            attn.k_proj.bias.fill_(100)
        ids = torch.randint(0, 17, (512,))
        stable = evaluate(model, ids)
        self.assertTrue(math.isfinite(stable["ppl"]))
        self.assertEqual(stable["targets"], 511)
        error = probe_eager(model, ids)["numerical_error"]
        self.assertGreater(error["nan_logits"] + error["inf_logits"], 0)
        self.assertEqual(error["targets"], 511)
        self.assertIn("self_attn", error["replay"])
        self.assertEqual(model.config._attn_implementation, "sdpa")
        self.assertEqual(stable, evaluate(model, ids))

    @unittest.skipUnless(importlib.util.find_spec("torch"), "requires torch")
    def test_failure_diagnostics(self):
        from types import SimpleNamespace
        from unittest.mock import patch

        import torch

        class BadModel(torch.nn.Module):
            device = "cpu"

            def forward(self, x, use_cache):
                scores = torch.zeros((*x.shape, 2))
                if x[0, -1]:
                    scores[0, -2, 0] = float("inf")
                return SimpleNamespace(logits=scores)

        ids = torch.zeros(513, dtype=torch.long)
        ids[-1] = 1
        record = {}
        with self.assertRaisesRegex(FloatingPointError, "Nonfinite NLL"):
            evaluate(BadModel(), ids, diagnostic=record)
        error = record["numerical_error"]
        self.assertEqual(
            (
                error["window"],
                error["start"],
                error["stop"],
                error["scored_before"],
                error["inf_logits"],
            ),
            (1, 256, 513, 511, 1),
        )
        json.dumps(record, allow_nan=False)
        with (
            patch("src.bench.windows", return_value=[(0, 1, 512)]),
            self.assertRaisesRegex(ValueError, "coverage scored=511 expected=512"),
        ):
            evaluate(BadModel(), ids)

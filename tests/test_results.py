"""Cross-check the public summary against the original full runs."""

import json
import math
from pathlib import Path
import unittest

from src.report import MODES, compare

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "data" / "raw" / "colab-iqkkvjv3" / "results"


def number(value, digits=2):
    return f"{value:,.{digits}f}".replace(",", " ").replace(".", ",")


class ResultsTests(unittest.TestCase):
    def test_summary(self):
        records = [
            json.loads((RUN / f"full-{mode}.json").read_text()) for mode in MODES
        ]
        summary = (ROOT / "README.md").read_text()
        rows = compare(records)
        for record, (mode, load, _, peak, saving, ppl, _, delta) in zip(records, rows):
            self.assertEqual(record["targets"], record["common"]["tokens"] - 1)
            self.assertAlmostEqual(math.log(ppl), record["nll"] / record["targets"])
            self.assertIn(number(record["targets"], 0), summary)
            expected = [
                mode,
                number(load),
                number(peak),
                number(saving) + " %" if saving else "—",
                number(ppl, 4),
                "+" + number(delta) + " %" if delta else "—",
            ]
            self.assertIn(
                expected,
                [
                    [cell.strip() for cell in line.strip("|").split("|")]
                    for line in summary.splitlines()
                    if line.startswith("|")
                ],
            )
        _, eight, four = records
        self.assertIn(number((eight["peak"] - four["peak"]) / 2**20), summary)
        self.assertIn(number(100 * (four["ppl"] / eight["ppl"] - 1)), summary)

"""Cross-check both public summaries against the original full runs."""

import json
import math
from pathlib import Path
import unittest

from src.report import MODES, compare

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "data" / "raw" / "colab-iqkkvjv3" / "results"


def number(value, digits=2, *, russian=False):
    formatted = f"{value:,.{digits}f}"
    return formatted.replace(",", " ").replace(".", ",") if russian else formatted


class ResultsTests(unittest.TestCase):
    def check_summary(self, filename, *, russian):
        records = [
            json.loads((RUN / f"full-{mode}.json").read_text()) for mode in MODES
        ]
        summary = (ROOT / filename).read_text(encoding="utf-8")
        rows = compare(records)
        table = [
            [cell.strip() for cell in line.strip("|").split("|")]
            for line in summary.splitlines()
            if line.startswith("|")
        ]
        percent = " %" if russian else "%"

        def fmt(value, digits=2):
            return number(value, digits, russian=russian)

        for record, (mode, load, _, peak, saving, ppl, _, delta) in zip(records, rows):
            with self.subTest(mode=mode):
                self.assertEqual(record["targets"], record["common"]["tokens"] - 1)
                self.assertAlmostEqual(math.log(ppl), record["nll"] / record["targets"])
                self.assertIn(fmt(record["targets"], 0), summary)
                expected = [
                    mode,
                    fmt(load),
                    fmt(peak),
                    fmt(saving) + percent if saving else "—",
                    fmt(ppl, 4),
                    "+" + fmt(delta) + percent if delta else "—",
                ]
                self.assertEqual([row for row in table if row[0] == mode], [expected])

        _, eight, four = records
        self.assertIn(fmt((eight["peak"] - four["peak"]) / 2**20), summary)
        self.assertIn(fmt(100 * (four["ppl"] / eight["ppl"] - 1)), summary)

    def test_summary_en(self):
        self.check_summary("README.md", russian=False)

    def test_summary_ru(self):
        self.check_summary("README.ru.md", russian=True)

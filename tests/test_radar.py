"""Unit tests for ai-fp-radar datasets, validation, bundling, and CLI."""

from __future__ import annotations

import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from scripts import build_dashboard_data, fp_cli, validate_data


class RadarTests(unittest.TestCase):
    def test_all_datasets_pass_agents_rules(self) -> None:
        errors = validate_data.validate_all(Path("data"))
        self.assertEqual(errors, [], f"Veri doğrulama hataları: {errors}")

    def test_build_bundle_contains_all_datasets_and_fp_scores(self) -> None:
        bundle = build_dashboard_data.build_bundle(Path("data"))
        self.assertIn("datasets", bundle)
        for key in build_dashboard_data.DATASETS:
            self.assertIn(key, bundle["datasets"])

        models = bundle["datasets"]["benchmarks"]["models"]
        self.assertGreater(len(models), 0)
        for m in models:
            self.assertIsNotNone(m["fp_score"])
            self.assertGreater(m["fp_score"], 0)

    def test_cli_benchmarks_and_arbitrage(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = fp_cli.main(["benchmarks", "--sort", "fp", "--limit", "5"])
        self.assertEqual(rc, 0)
        output = buf.getvalue()
        self.assertIn("F/P Skor", output)
        self.assertIn("GPT-6.2 Sol Max", output)

        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            rc2 = fp_cli.main(["arbitrage", "--fx", "52.0"])
        self.assertEqual(rc2, 0)
        output2 = buf2.getvalue()
        self.assertIn("52.00 TL", output2)
        self.assertIn("Claude Pro", output2)

    def test_cli_local_and_privacy(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = fp_cli.main(["local", "--vram", "16"])
        self.assertEqual(rc, 0)
        self.assertIn("qwen3.5:9b", buf.getvalue())

        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            rc2 = fp_cli.main(["privacy", "--query", "deepseek"])
        self.assertEqual(rc2, 0)
        self.assertIn("DeepSeek", buf2.getvalue())

    def test_no_grey_market_recommended_in_aggregators(self) -> None:
        aggs = json.loads(Path("data/aggregators.json").read_text(encoding="utf-8"))
        for item in aggs["aggregators"]:
            self.assertNotIn("paylaşımlı", item["name"].lower())
            self.assertTrue(item["source_url"].startswith("https://"))


if __name__ == "__main__":
    unittest.main()

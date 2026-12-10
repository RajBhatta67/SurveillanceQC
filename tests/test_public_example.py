"""Keep documented commands and frozen public-example output reproducible."""

import contextlib
import io
import json
import unittest
from pathlib import Path

from surveillanceqc.cli import main

ROOT = Path(__file__).resolve().parents[1]


class PublicExampleTests(unittest.TestCase):
    def run_example(self, csv, schema):
        before = csv.read_bytes()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main([str(csv), "--config", str(schema)])
        self.assertEqual(csv.read_bytes(), before)
        return code, out.getvalue()

    def test_frozen_cdc_report_matches_executed_command(self):
        directory = ROOT / "examples/cdc_measles"
        code, output = self.run_example(directory / "annual.csv", directory / "schema.toml")
        self.assertEqual(code, 0)
        self.assertEqual(output, (directory / "report.json").read_text(encoding="utf-8"))
        report = json.loads(output)
        self.assertEqual(report["rows_read"], 3)
        self.assertEqual(report["findings"], [])
        self.assertEqual(report["subset_check"], "skipped_no_definition")

    def test_documented_synthetic_comparison_has_expected_findings(self):
        code, output = self.run_example(
            ROOT / "examples/synthetic_issues.csv", ROOT / "examples/schema.toml"
        )
        report = json.loads(output)
        self.assertEqual(code, 1)
        self.assertEqual(report["summary"], {"error": 4, "warning": 2})
        negative = [f for f in report["findings"] if f["code"] == "NEGATIVE_COUNT"]
        self.assertEqual(negative[0]["rows"], [6])

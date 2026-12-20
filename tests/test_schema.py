"""Exercise schemas through the CLI, including precedence and input preservation."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from surveillanceqc.cli import main


class SchemaTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.csv = self.root / "input.csv"
        self.csv.write_text("iso3,date,cases\nZZZ,2024,NA\n", encoding="utf-8")
        self.schema = self.root / "schema.toml"
        self.schema.write_text(
            'country="iso3"\nperiod="date"\ncounts=["cases"]\n'
            'frequency="year"\nmissing_tokens=["NA"]\n',
            encoding="utf-8",
        )

    def run_cli(self, *flags):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main([str(self.csv), "--config", str(self.schema), *flags])
        return code, out.getvalue(), err.getvalue()

    def test_custom_mapping_missing_tokens_and_source_preservation(self):
        before = self.csv.read_bytes()
        code, out, err = self.run_cli()
        report = json.loads(out)
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(report["findings"][0]["code"], "MISSING_COUNT")
        self.assertEqual(report["config"]["counts"], ["cases"])
        self.assertEqual(self.csv.read_bytes(), before)

    def test_explicit_flags_replace_config_values(self):
        code, out, _ = self.run_cli("--frequency", "month", "--missing-token", "unknown")
        report = json.loads(out)
        self.assertEqual(code, 1)
        self.assertEqual(report["config"]["missing_tokens"], ["unknown"])
        self.assertEqual(
            {f["code"] for f in report["findings"]}, {"INVALID_PERIOD", "INVALID_COUNT"}
        )

    def test_bad_config_produces_operational_error_without_report(self):
        for content in (
            'typo="x"',
            'counts="cases"',
            "country=4",
            "counts=[4]",
            'frequency="week"',
            "counts=[",
            "counts=[]",
        ):
            with self.subTest(content=content):
                self.schema.write_text(content, encoding="utf-8")
                code, out, err = self.run_cli()
                self.assertEqual((code, out), (2, ""))
                self.assertIn("surveillanceqc:", err)

    def test_relationships_checked_after_overrides(self):
        self.schema.write_text(
            'country="date"\nperiod="date"\nfrequency="year"\ncounts=["cases"]\n[missing_by_column]\ncases=["NA"]\n',
            encoding="utf-8",
        )
        self.assertEqual(self.run_cli()[0], 2)
        code, out, _ = self.run_cli("--country", "iso3")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["findings"][0]["code"], "MISSING_COUNT")

    def test_missing_config(self):
        self.schema.unlink()
        self.assertEqual(self.run_cli()[0], 2)

    def test_text_explains_findings_and_record_numbers(self):
        code, out, _ = self.run_cli("--format", "text", "--fail-on", "warning")
        self.assertEqual(code, 1)
        self.assertIn("Review:", out)
        self.assertIn("a missing count is not zero", out)
        self.assertIn("header as record 1", out)

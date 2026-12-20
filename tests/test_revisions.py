"""End-to-end tests for paired CSV reports."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from surveillanceqc.checks import Config, check_csv
from surveillanceqc.cli import main
from surveillanceqc.compare import compare_csv

EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "revisions"


class Revisions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cfg = Config(
            counts=("cases",), year_column="year", month_column="month", missing_tokens=("NA",)
        )

    def write(self, name, rows, header="country,year,month,cases"):
        path = self.root / name
        path.write_text(header + "\n" + rows, encoding="utf-8")
        return path

    def cli(self, *args):
        with redirect_stdout(io.StringIO()) as stream:
            code = main(list(map(str, args)))
        return code, stream.getvalue()

    def test_offline_demo_is_current(self):
        code, page = self.cli(
            "compare",
            EXAMPLES / "before.csv",
            EXAMPLES / "after.csv",
            "--config",
            EXAMPLES / "schema.toml",
            "--format",
            "html",
        )
        self.assertEqual(code, 0)
        self.assertEqual(page, (EXAMPLES / "demo.html").read_text(encoding="utf-8"))

    def test_examples(self):
        args = (
            "compare",
            EXAMPLES / "before.csv",
            EXAMPLES / "after.csv",
            "--config",
            EXAMPLES / "schema.toml",
        )
        code, out = self.cli(*args)
        self.assertEqual(code, 0)
        r = json.loads(out)
        self.assertEqual(
            r["event_counts"],
            dict(missing_to_zero=1, zero_to_missing=1, revised_down=1, revised_up=1),
        )
        self.assertEqual(r["inputs"][0]["missing_by_count"], {"cases": 1})
        self.assertEqual(r["events"][0]["key"], ["A", "2024-01"])
        self.assertIsNone(r["events"][0]["old"])
        self.assertEqual(self.cli(*args, "--fail-on", "warning")[0], 1)
        code, out = self.cli(
            "zeros",
            EXAMPLES / "after.csv",
            EXAMPLES / "annual.csv",
            "--config",
            EXAMPLES / "schema.toml",
            "--format",
            "text",
        )
        self.assertEqual(code, 1)
        self.assertIn("positive_month_against_zero", out)

    def test_strata_reordering_and_numeric_equality(self):
        header = "country,period,group,cases"
        left = self.write("l", "X,2020-01,a,0\nX,2020-01,b,1\nX,2020-01,c,\n", header)
        right = self.write("r", "X,2020-01,c,2\nX,2020-01,b,\nX,2020-01,a,0.0\n", header)
        original = left.read_bytes(), right.read_bytes()
        cfg = Config(counts=("cases",), key_columns=("group",))
        r = compare_csv(left, right, cfg)
        self.assertEqual(r["event_counts"], dict(count_to_missing=1, missing_to_count=1))
        self.assertEqual(r["coverage"]["compared_cells"], 3)
        self.assertEqual(original, (left.read_bytes(), right.read_bytes()))

    def test_invalid_and_unmatched(self):
        left = self.write("l", "X,2020,1,-1\nY,2020,1,1")
        right = self.write("r", "X,2020,1,0\nZ,2020,1,1")
        r = compare_csv(left, right, self.cfg)
        self.assertFalse(r["analysis_complete"])
        self.assertEqual(r["event_counts"], dict(added=1, removed=1, invalid_operand=1))
        self.assertEqual(r["coverage"]["skipped_cells"], 1)

    def test_bad_period_or_duplicate_blocks_alignment(self):
        left = self.write("l", "X,2020,1,0\n")
        for month in ("01", "13", "1.0", "", "000", "NA"):
            with self.subTest(month=month):
                right = self.write("r", f"X,2020,1,0\nX,2020,{month},2")
                r = compare_csv(left, right, self.cfg)
                self.assertTrue(r["blocked"])
                self.assertEqual(r["events"], [])
        with self.assertRaises(ValueError):
            Config(year_column="year")
        with self.assertRaises(ValueError):
            compare_csv(left, left, Config(frequency="year"), annual_period="year")

    def test_annual_evidence(self):
        monthly = self.write(
            "m",
            "".join(f"A,2020,{i},0\n" for i in range(1, 13))
            + "B,2020,1,NA\nC,2020,1,0\nD,2020,1,2\nE,2020,1,bad\n",
        )
        yearly = self.write(
            "y", "".join(f"{k},2020,0\n" for k in "ABCDEF") + "G,2020,5\n", "country,year,cases"
        )
        r = compare_csv(monthly, yearly, self.cfg, annual_period="year")
        self.assertEqual(r["coverage"], dict(annual_zeros=6, fully_supported_zeros=1))
        self.assertEqual(
            r["event_counts"],
            dict(
                zero_without_observations=2,
                zero_partial_coverage=1,
                positive_month_against_zero=1,
                invalid_monthly_evidence=1,
            ),
        )
        self.assertEqual([e["months_present"] for e in r["events"]], [1, 1, 1, 1, 0])
        self.assertEqual(r["events"][2]["positive_records"], [16])
        self.assertEqual(r["events"][3]["invalid_records"], [17])
        self.assertFalse(r["analysis_complete"])

    def test_html_escapes_input(self):
        payload = "</script><script>alert(1)</script>"
        left = self.write("l", f"{payload},2020,1,0")
        right = self.write("r", f"{payload},2020,1,5")
        flags = (
            "--year-column",
            "year",
            "--month-column",
            "month",
            "--count",
            "cases",
            "--format",
            "html",
        )
        code, out = self.cli("compare", left, right, *flags)
        self.assertEqual(code, 0)
        self.assertNotIn(payload, out)
        self.assertIn("default-src 'none'", out)
        data = json.loads(out.split('id="data">')[1].split("</script>")[0])
        self.assertEqual(data["events"][0]["key"][0], payload)
        self.assertEqual(self.cli(left, *flags)[0], 0)
        self.assertEqual(check_csv(left, self.cfg)["rows_read"], 1)

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from surveillanceqc import Config, check_csv
from surveillanceqc.cli import main


class ReportContract(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "input.csv"

    def check(self, body, **options):
        self.path.write_text("country,period,total_cases,lab_confirmed\n" + body, encoding="utf-8")
        return check_csv(self.path, Config(**options))

    def test_identity_coverage(self):
        for body in ("", "A,2024-01\n", ",2024-13,5,1\n"):
            report = self.check(body, subset_basis="same scope")
            self.assertFalse(report["analysis_complete"])
            self.assertEqual(report["subset_coverage"]["rows_compared"], 0)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main([str(self.path)]), 1)

    def test_ambiguous_gap_is_scoped_to_rejected_group(self):
        report = self.check(
            "A,2024-01,1,0\nA,2024-2,1,0\nA,2024-03,1,0\nB,2024-01,1,0\nB,2024-03,1,0\n"
        )
        gaps = {
            f["context"]["group"]["country"]: f["code"]
            for f in report["findings"]
            if "group" in f["context"]
        }
        self.assertEqual(gaps, {"A": "POSSIBLE_PERIOD_GAP", "B": "PERIOD_GAP"})

    def test_markers_by_column(self):
        body = "NA,2024-01,NA,0\n"
        report = self.check(body, missing_tokens=("NA",))
        self.assertEqual([f["code"] for f in report["findings"]], ["MISSING_COUNT"])
        report = self.check(body, missing_by_column={"country": ("NA",)})
        self.assertEqual([f["code"] for f in report["findings"]], ["MISSING_KEY", "INVALID_COUNT"])

    def test_unicode_and_duplicate_evidence(self):
        report = self.check("Côte,2024-01,1,0\nCo\u0302te,2024-01,2,0\nCôte,2024-01,2,0\n")
        variant, duplicate = report["findings"]
        self.assertEqual(variant["code"], "KEY_UNICODE_VARIANT")
        self.assertEqual(duplicate["rows"], [2, 4])
        self.assertEqual(duplicate["context"]["differing_count_tokens"], ["total_cases"])

    def test_utf8_and_no_overwrite(self):
        self.check("नेपाल,2024-01,1,0\nनेपाल,2024-03,1,0\n")
        p = subprocess.run(
            [sys.executable, "-m", "surveillanceqc", str(self.path)],
            capture_output=True,
            env=dict(os.environ, PYTHONIOENCODING="cp1252"),
        )
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("नेपाल", p.stdout.decode("utf-8"))
        out = self.path.with_suffix(".json")
        self.assertEqual(main([str(self.path), "--output", str(out)]), 0)
        self.assertEqual(json.loads(out.read_bytes()), json.loads(p.stdout))
        before = self.path.read_bytes()
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main([str(self.path), "--output", str(self.path)]), 2)
        self.assertEqual(before, self.path.read_bytes())

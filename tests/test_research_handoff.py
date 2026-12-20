"""Synthetic tests for the new handoff adapter; no private data are bundled."""

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "handoff_audit", Path(__file__).resolve().parents[1] / "tools/check_research_handoff.py"
)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class HandoffTest(unittest.TestCase):
    def test_period_join_keeps_original_fields_and_counts(self):
        rows = [dict(year="2024", month="01", count="", iso3="ZZZ")]
        converted = audit.normalize(list(rows[0]), rows, "month")
        self.assertEqual(converted[0]["qc_period"], "2024-01")
        self.assertEqual(converted[0]["count"], "")
        self.assertEqual(converted[0]["month"], "01")
        self.assertNotIn("qc_period", rows[0])

    def test_invalid_period_is_not_repaired(self):
        self.assertTrue(
            audit.period_text(dict(year="2024", month="13"), "month").startswith("INVALID_MONTH")
        )
        self.assertTrue(
            audit.period_text(dict(year="", month="1"), "month").startswith("INVALID_YEAR")
        )
        self.assertEqual(audit.period_text(dict(year="2024"), "year"), "2024")

    def test_subset_eligibility_requires_all_four_valid(self):
        row = {f"measles_{c}": "1" for c in audit.COMPONENTS}
        self.assertTrue(audit.eligible(row, "measles"))
        for value in ["", "NA", "-1", "1.5"]:
            with self.subTest(value=value):
                self.assertFalse(audit.eligible(dict(row, measles_clinical=value), "measles"))

    def test_compare_missing_tokens_and_numeric_format(self):
        row = dict(iso3="ZZZ", year="2024", month="1", region="AFRO", count="", other="2")
        other = dict(row, region="AFR", count="NA", other="2.0", month="01")
        comparison = audit.compare_rows([row], [other], "month")
        self.assertEqual(comparison["differences_by_column"], {"region": 1})

    def test_compare_refuses_duplicate_overwrite(self):
        row = dict(iso3="ZZZ", year="2024", month="1", count="2")
        with self.assertRaises(ValueError):
            audit.compare_rows([row, row], [row], "month")

    def test_compare_refuses_fractional_calendar_key(self):
        row = dict(iso3="ZZZ", year="2024", month="1.5", count="2")
        result = audit.compare_rows([row], [row], "month")
        self.assertFalse(result["analysis_complete"])
        self.assertEqual(result["skipped_left_records"][0]["source_record"], 2)

    def test_outputs_cannot_be_inside_handoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                audit.run(root, root / "output")

    def test_invalid_is_distinct_from_missing_and_zero(self):
        self.assertEqual(audit.parse_number("NA").status, "missing")
        self.assertEqual(audit.parse_number("").status, "missing")
        self.assertEqual(audit.parse_number("0").status, "valid")
        for value in ["oops", "NaN", "Infinity", "1_000", "1,000"]:
            with self.subTest(value=value):
                self.assertEqual(audit.parse_number(value).status, "invalid")
        self.assertEqual(audit.parse_number("1.5", whole=True).status, "invalid")
        self.assertEqual(audit.parse_number("1.5").status, "valid")

    def test_invalid_count_does_not_abort_eligibility(self):
        row = {f"measles_{c}": "1" for c in audit.COMPONENTS}
        self.assertFalse(audit.eligible(dict(row, measles_clinical="oops"), "measles"))

    def test_invalid_period_token_preserved_in_projection(self):
        row = dict(iso3="ZZZ", year="oops", month="1", measles_total="text")
        result = audit.normalize(list(row), [row], "month")[0]
        self.assertEqual(result["year"], "oops")
        self.assertEqual(result["measles_total"], "text")
        self.assertEqual(result["qc_period"], "INVALID_YEAR:oops")
        issues = audit.numeric_issues([row])
        self.assertEqual({r["column"] for r in issues}, {"year", "measles_total"})
        self.assertTrue(all(r["source_record"] == 2 for r in issues))

    def test_invalid_operand_skips_comparison_instead_of_equal_or_difference(self):
        row = dict(iso3="ZZZ", year="2024", month="1", measles_total="oops")
        for right in [dict(row), dict(row, measles_total="0"), dict(row, measles_total="NA")]:
            with self.subTest(right=right):
                result = audit.compare_rows([row], [right], "month")
                self.assertFalse(result["analysis_complete"])
                self.assertEqual(result["differences_by_column"], {})
                self.assertEqual(result["skipped_numeric_comparisons"][0]["left"], "oops")

    def test_missing_does_not_compare_equal_to_zero(self):
        row = dict(iso3="ZZZ", year="2024", month="1", measles_total="")
        result = audit.compare_rows([row], [dict(row, measles_total="0")], "month")
        self.assertEqual(result["differences_by_column"], {"measles_total": 1})
        self.assertTrue(result["analysis_complete"])

    def test_empty_comparison(self):
        self.assertEqual(audit.compare_rows([], [], "month")["shared_keys"], 0)
        self.assertFalse(audit.compare_rows([], [], "month")["analysis_complete"])

    def test_column_drift_and_merged_context(self):
        row = self.synthetic_row("month")
        truncated = row.copy()
        del truncated["country"]
        result = audit.compare_rows([row], [truncated], "month", allow_right_extras=True)
        self.assertFalse(result["analysis_complete"])
        self.assertEqual(result["left_only_columns"], ["country"])
        merged = dict(row, annual_context="extra")
        self.assertFalse(audit.compare_rows([row], [merged], "month")["analysis_complete"])
        result = audit.compare_rows([row], [merged], "month", allow_right_extras=True)
        self.assertTrue(result["analysis_complete"])
        self.assertEqual(result["right_only_columns"], ["annual_context"])

    @staticmethod
    def synthetic_row(frequency):
        row = dict(region="SYNTHETIC", country="Exampleland", iso3="ZZZ", year="2024")
        if frequency == "month":
            row["month"] = "1"
        counts = audit.MONTH_COUNTS if frequency == "month" else audit.YEAR_COUNTS
        row.update({c: "1" for c in counts})
        row.update(measles_total="3", rubella_total="3")
        if frequency == "year":
            row["discarded_non_measles_rubella_cases_per_100000_total_population"] = "1.25"
        return row

    def calendar(self):
        return [dict(self.synthetic_row("month"), month=str(m)) for m in range(1, 13)]

    def test_only_complete_calendar_can_produce_a_mismatch(self):
        annual = self.synthetic_row("year")
        months = self.calendar()
        full = audit.reconcile_annual([annual], months)
        self.assertTrue(full["analysis_complete"])
        self.assertEqual(full["measles"]["measles_total"]["unequal_available_monthly_sums"], 1)
        for absent in (1, 6, 12):
            rows = [r for r in months if int(r["month"]) != absent]
            result = audit.reconcile_annual([annual], rows)
            self.assertFalse(result["analysis_complete"])
            self.assertEqual(result["incomplete_calendars"][0]["missing_months"], [absent])
            self.assertEqual(result["measles"]["measles_total"]["observed_monthly_sums"], 0)

    def test_unpaired_years_are_visible(self):
        annual = dict(self.synthetic_row("year"), measles_total="0")
        result = audit.reconcile_annual([annual], [])
        self.assertFalse(result["analysis_complete"])
        self.assertEqual(
            result["measles"]["measles_total"]["annual_zero_without_monthly_values"], 1
        )
        result = audit.reconcile_annual([], self.calendar())
        self.assertFalse(result["analysis_complete"])
        self.assertEqual(result["monthly_only_keys"], [("ZZZ", "2024")])

    def test_reconciliation_skips_entire_invalid_monthly_sum(self):
        annual = self.synthetic_row("year")
        valid = self.synthetic_row("month")
        invalid = dict(valid, month="2", measles_total="oops")
        result = audit.reconcile_annual([annual], [valid, invalid, *self.calendar()[2:]])
        self.assertFalse(result["analysis_complete"])
        totals = result["measles"]["measles_total"]
        self.assertEqual(totals["observed_monthly_sums"], 0)
        self.assertEqual(totals["unequal_available_monthly_sums"], 0)
        self.assertEqual(len(totals["skipped_comparisons"]), 1)

    def test_reconciliation_skips_entire_missing_monthly_sum(self):
        annual = self.synthetic_row("year")
        valid = self.synthetic_row("month")
        missing = dict(valid, month="2", measles_total="")
        result = audit.reconcile_annual([annual], [valid, missing, *self.calendar()[2:]])
        self.assertFalse(result["analysis_complete"])
        totals = result["measles"]["measles_total"]
        self.assertEqual(totals["observed_monthly_sums"], 0)
        self.assertEqual(totals["unequal_available_monthly_sums"], 0)
        self.assertEqual(len(totals["skipped_comparisons"]), 1)

    def test_read_csv_rejects_duplicate_or_empty_headers(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            for text in ["country,country\nA,B\n", "country,\nA,B\n", ""]:
                with self.subTest(text=text):
                    path.write_text(text, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        audit.read_csv(path)

    def test_invalid_rate_is_not_reported_as_missing(self):
        annual = dict(
            self.synthetic_row("year"),
            discarded_non_measles_rubella_cases_per_100000_total_population="oops",
        )
        result = audit.reconcile_annual([annual], [self.synthetic_row("month")])
        stats = result["annual_2012_2024"]
        self.assertEqual(stats["discarded_present_rate_missing"], 0)
        self.assertEqual(stats["invalid_numeric_cells"], 1)
        self.assertFalse(result["analysis_complete"])

    def test_every_input_must_be_verified_before_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, output = Path(tmp) / "handoff", Path(tmp) / "out"
            records = []
            for path, freq, _ in audit.SOURCES.values():
                target = root / "research_v6" / path
                row = self.synthetic_row(freq)
                audit.write_csv(target, list(row), [row])
                records.append(
                    dict(
                        path=target.relative_to(root).as_posix(),
                        sha256=audit.sha(target),
                        bytes=target.stat().st_size,
                    )
                )
            for checksums, manifest, workbook, reason in (
                ([], [], False, "SHA256SUMS"),
                (records[:-1], records, False, "SHA256SUMS"),
                (records, records[:-1], False, "FILE_MANIFEST"),
                (records, records, True, "SHA256SUMS"),
                (records * 2, records, False, "Duplicate checksum"),
                (records, records * 2, False, "Duplicate manifest"),
            ):
                audit.write_json(root / "FILE_MANIFEST.json", dict(files=manifest))
                (root / "SHA256SUMS.txt").write_text(
                    "".join(r["sha256"] + "  " + r["path"] + "\n" for r in checksums)
                )
                with self.assertRaisesRegex(ValueError, reason):
                    audit.run(root, output, verify_workbook=workbook)
                self.assertFalse(output.exists())

    def test_unmatched_records_in_either_direction(self):
        months = self.calendar()
        for left, right in [(months, months[:1]), (months[:1], months)]:
            self.assertFalse(audit.compare_rows(left, right, "month")["analysis_complete"])

    def test_partial_year_lower_bound_is_conditional(self):
        months = self.calendar()[:-1]
        annual = self.synthetic_row("year")
        for total, expected in [("5", 1), ("33", 0), ("35", 0), ("NA", 0)]:
            r = audit.reconcile_annual([dict(annual, measles_total=total)], months)
            field = r["measles"]["measles_total"]
            self.assertFalse(r["analysis_complete"])
            self.assertEqual(field["full_year_mismatches"], [])
            conflicts = field["conditional_lower_bound_conflicts"]
            self.assertEqual(len(conflicts), expected)
            if expected:
                self.assertEqual(conflicts[0]["observed_sum"], "33")
                self.assertEqual(conflicts[0]["key"], ("ZZZ", "2024"))
        for token in ("-1", "oops"):
            months[0]["measles_total"] = token
            r = audit.reconcile_annual([annual], months)
            self.assertEqual(r["measles"]["measles_total"]["conditional_lower_bound_conflicts"], [])

    def test_full_calendar_handoff_and_dropped_column(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "handoff"
            for dropped in (False, True):
                records = []
                for label, (path, freq, _) in audit.SOURCES.items():
                    target = root / "research_v6" / path
                    rows = self.calendar() if freq == "month" else [self.synthetic_row(freq)]
                    if freq == "year":
                        rows[0]["discarded_cases"] = "-5"
                    if dropped and label == "reference_monthly":
                        for row in rows:
                            del row["country"]
                    audit.write_csv(target, list(rows[0]), rows)
                    records.append(
                        dict(
                            path=target.relative_to(root).as_posix(),
                            sha256=audit.sha(target),
                            bytes=target.stat().st_size,
                        )
                    )
                audit.write_json(root / "FILE_MANIFEST.json", dict(files=records))
                (root / "SHA256SUMS.txt").write_text(
                    "".join(r["sha256"].upper() + " *./" + r["path"] + "\n" for r in records)
                )
                if dropped:
                    with self.assertRaisesRegex(ValueError, "reference_monthly.*country"):
                        audit.run(root, Path(tmp) / "dropped")
                else:
                    result = audit.run(root, Path(tmp) / "full")
                    self.assertTrue(result["analysis_complete"])
                    self.assertTrue(result["originals_unchanged"])
                    self.assertEqual(result["finding_counts"]["annual_mismatches"], 8)
                    field = result["annual_monthly_2012_2024"]["measles"]["measles_total"]
                    self.assertEqual(field["full_year_mismatches"][0]["monthly_sum"], "36")
                    investigation = result["investigation"]
                    self.assertEqual(investigation["original_annual"]["negative_cells"], 1)
                    self.assertEqual(investigation["annual_negative_residual_matches"], 1)
                    self.assertEqual(
                        investigation["all_annual_residuals"], dict(evaluated=1, matches=1)
                    )
                    argv = ["audit", "--handoff", str(root), "--output", str(Path(tmp) / "cli")]
                    with (
                        patch.object(sys, "argv", argv),
                        contextlib.redirect_stdout(io.StringIO()) as out,
                    ):
                        self.assertEqual(audit.main(), 1)
                        self.assertIn('"annual_mismatches": 8', out.getvalue())
                    with patch.object(sys, "argv", argv), contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(audit.main(), 2)

    def test_full_synthetic_audit_with_invalid_tokens_finishes_and_preserves_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, output = Path(tmp) / "handoff", Path(tmp) / "output"
            records = []
            for label, (path, frequency, _) in audit.SOURCES.items():
                row = self.synthetic_row(frequency)
                if label == "original_monthly":
                    row["measles_clinical"] = "oops"
                if label == "original_annual":
                    row["discarded_cases"] = "NaN"
                if label == "reference_monthly":
                    row["measles_lab_confirmed"] = "50"
                    row["rubella_total"] = "NA"
                if label == "later_monthly":
                    row["year"] = "not-a-year"
                target = root / "research_v6" / path
                audit.write_csv(target, list(row), [row])
                records.append(
                    dict(
                        path=target.relative_to(root).as_posix(),
                        sha256=audit.sha(target),
                        bytes=target.stat().st_size,
                    )
                )
            audit.write_json(root / "FILE_MANIFEST.json", dict(files=records))
            (root / "SHA256SUMS.txt").write_text(
                "".join(r["sha256"] + "  " + r["path"] + "\n" for r in records)
            )
            result = audit.run(root, output)
            self.assertFalse(result["analysis_complete"])
            self.assertTrue(result["originals_unchanged"])
            self.assertEqual(result["invalid_numeric_cells"], 3)
            self.assertEqual(result["finding_counts"]["subset_violations"], 1)
            self.assertEqual(result["finding_counts"]["component_mismatches"], 1)
            self.assertFalse(
                result["sources"]["reference_monthly"]["subset"]["rubella"]["analysis_complete"]
            )
            self.assertEqual(result["investigation"]["reference_monthly"]["negative_cells"], 0)
            invalid = json.loads((output / "evidence/invalid_numeric_values.json").read_text())
            self.assertEqual({r["value"] for r in invalid}, {"oops", "NaN", "not-a-year"})
            source = result["sources"]["original_monthly"]
            self.assertEqual(source["findings_by_code"]["INVALID_COUNT"], 1)
            self.assertFalse(source["subset"]["measles"]["analysis_complete"])
            self.assertEqual(source["subset"]["measles"]["eligible_rows"], 0)
            _, converted = audit.read_csv(output / "normalized/original_monthly.csv")
            self.assertEqual(converted[0]["measles_clinical"], "oops")
            # All synthetic counts are nonnegative: an empty negative table
            # must still be written successfully.
            _, negatives = audit.read_csv(output / "evidence/negative_counts.csv")
            self.assertEqual(negatives, [])


@unittest.skipUnless(importlib.util.find_spec("openpyxl"), "optional openpyxl dependency required")
class WorkbookMappingTest(unittest.TestCase):
    def make_workbook(self, labels=None):
        from openpyxl import Workbook

        wb = Workbook()
        ws = wb.active
        ws.title = "WEB"
        row = HandoffTest.synthetic_row("month")
        row["measles_clinical"] = "4"
        row["measles_epi_linked"] = "3"
        row["measles_lab_confirmed"] = "5"
        row["measles_total"] = "12"
        labels = list(audit.WORKBOOK_FIELDS) if labels is None else labels
        ws.append(labels)
        ws.append([row[audit.WORKBOOK_FIELDS[label]] for label in labels])
        wb.create_sheet("Read Me")["B12"] = "SYNTHETIC"
        return wb, row

    def test_reordered_csv_columns_cannot_change_workbook_extraction(self):
        wb, row = self.make_workbook()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / audit.WORKBOOK_RELATIVE_PATH
            path.parent.mkdir(parents=True)
            wb.save(path)
            audit.write_csv(root / "normal.csv", list(row), [row])
            audit.write_csv(root / "reordered.csv", list(reversed(row)), [row])
            _, normal_rows = audit.read_csv(root / "normal.csv")
            _, reordered_rows = audit.read_csv(root / "reordered.csv")
            first = audit.workbook_comparison(root, root / "first", normal_rows)
            second = audit.workbook_comparison(root, root / "second", reordered_rows)
            self.assertTrue(first["analysis_complete"])
            self.assertTrue(second["analysis_complete"])
            self.assertEqual(second["differences_by_column"], {})
            self.assertEqual(first["new_extraction_sha256"], second["new_extraction_sha256"])
            self.assertEqual(
                (root / "first/normalized/later_workbook_new_extraction.csv").read_bytes(),
                (root / "second/normalized/later_workbook_new_extraction.csv").read_bytes(),
            )
        wb.close()

    def test_reordered_workbook_headers_map_to_same_fields(self):
        wb, row = self.make_workbook(list(reversed(audit.WORKBOOK_FIELDS)))
        extracted, mapping = audit.extract_workbook(wb)
        self.assertEqual(extracted, [row])
        self.assertEqual(mapping, [2])
        wb.close()

    def test_unknown_or_duplicate_workbook_headers_rejected(self):
        for replacement in ["Unreviewed", "Country"]:
            with self.subTest(replacement=replacement):
                wb, _ = self.make_workbook()
                wb["WEB"]["A1"] = replacement
                with self.assertRaises(ValueError):
                    audit.extract_workbook(wb)
                wb.close()


if __name__ == "__main__":
    unittest.main()

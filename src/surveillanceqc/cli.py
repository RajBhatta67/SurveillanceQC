"""CLI: stdout is the report; input is never opened for writing."""

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .checks import Config, check_csv
from .compare import compare_csv, render_comparison
from .html_report import render_html
from .schema import load_schema

GUIDANCE = {
    "POSSIBLE_PERIOD_GAP": "Review rejected dates in this group before concluding a period is absent.",
    "KEY_UNICODE_VARIANT": "Compare the original labels before combining groups.",
    "EMPTY_FILE": "Check that the export contains a header and observations.",
    "INVALID_HEADER": "Give every column a unique, nonblank name in the source export.",
    "MISSING_COLUMNS": "Check the schema column mapping against the CSV header.",
    "ROW_WIDTH": "Inspect delimiters and quoting in this CSV record.",
    "MISSING_KEY": "Investigate the missing identity; do not infer a country or stratum.",
    "KEY_WHITESPACE": "Review whitespace with the source owner before normalizing identities.",
    "MISSING_PERIOD": "Recover the reporting period from the source if available.",
    "INVALID_PERIOD": "Check the configured frequency and use YYYY-MM or YYYY periods.",
    "DUPLICATE_KEY": "Check for strata or revisions before deciding whether records are duplicates.",
    "MISSING_COUNT": "Check the missing-value definition; a missing count is not zero.",
    "INVALID_COUNT": "Check whether this field contains a rate, suppression marker, or export error.",
    "NEGATIVE_COUNT": "Check whether revisions or adjustments explain the negative value.",
    "SUBSET_EXCEEDS_TOTAL": "Verify shared scope and definitions before investigating the counts.",
    "PERIOD_GAP": "Confirm the reporting schedule; an absent record does not imply zero cases.",
    "NO_OBSERVATIONS": "Check export filters and whether observations were expected.",
    "MALFORMED_CSV": "Repair CSV quoting or delimiters and rerun; current results are partial.",
}


def render_text(report: dict) -> str:
    s = report["summary"]
    lines = [
        f"SurveillanceQC {report['tool_version']} — {report['source']['name']}",
        f"{report['rows_read']} records; {s['error']} error(s); {s['warning']} warning(s)",
        f"Analysis complete: {report['analysis_complete']}",
        f"Subset check: {report['subset_check']}",
    ]
    if report["subset_coverage"] is not None:
        coverage = report["subset_coverage"]
        lines.append(
            "Subset coverage: "
            f"{coverage['rows_compared']} compared; "
            f"{coverage['rows_not_compared']} not compared; "
            f"complete: {coverage['complete']}"
        )
    for finding in report["findings"]:
        location = f"records {finding['rows']}" if finding["rows"] else "file/group"
        lines.append(
            f"{finding['severity'].upper()} {finding['code']} ({location}; {', '.join(finding['columns'])}): {finding['message']}"
        )
        if finding["context"]:
            lines.append("  " + json.dumps(finding["context"], ensure_ascii=False, sort_keys=True))
        lines.append("  Review: " + GUIDANCE[finding["code"]])
    lines.append(
        "Record numbers include the header as record 1; multiline cells count as one record."
    )
    lines.append(
        "Findings assess the configured schema; they do not validate surveillance accuracy."
    )
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    mode = argv.pop(0) if argv and argv[0] in ("compare", "zeros") else "check"
    parser = argparse.ArgumentParser(
        description="Audit a CSV. Also available: compare OLD NEW and zeros MONTHLY ANNUAL."
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("csv", type=Path)
    if mode != "check":
        parser.add_argument("second", type=Path)
    if mode == "zeros":
        parser.add_argument("--annual-period", default="year")
    parser.add_argument("--year-column")
    parser.add_argument("--month-column")
    parser.add_argument(
        "--output", type=Path, help="Create a new UTF-8 report file. Existing paths are refused."
    )
    parser.add_argument(
        "--config", type=Path, help="TOML schema file; explicit CLI flags override it."
    )
    parser.add_argument("--country")
    parser.add_argument("--period")
    parser.add_argument("--frequency", choices=["month", "year"])
    parser.add_argument(
        "--count",
        action="append",
        help="Count column; repeat. Defaults to total_cases and lab_confirmed.",
    )
    parser.add_argument(
        "--key-column",
        action="append",
        help="Additional identity column, e.g. disease; repeat.",
    )
    parser.add_argument(
        "--missing-token",
        action="append",
        help="Missing marker for counts and period. Configure key markers separately in TOML.",
    )
    parser.add_argument("--lab")
    parser.add_argument("--total")
    parser.add_argument(
        "--subset-basis",
        help="Enable lab <= total ONLY with documented subset and same scope; record rationale/source here.",
    )
    parser.add_argument("--format", choices=["json", "text", "html"], default="json")
    parser.add_argument("--fail-on", choices=["error", "warning"], default="error")
    args = parser.parse_args(argv)
    try:
        values = load_schema(args.config) if args.config else {}
        for name in (
            "country",
            "period",
            "frequency",
            "lab",
            "total",
            "subset_basis",
            "year_column",
            "month_column",
        ):
            value = getattr(args, name)
            if value is not None:
                values[name] = value
        for flag, name in (
            ("count", "counts"),
            ("key_column", "key_columns"),
            ("missing_token", "missing_tokens"),
        ):
            value = getattr(args, flag)
            if value is not None:
                values[name] = tuple(value)
        cfg = Config(**values)
        if cfg.subset_basis is None and ("lab" in values or "total" in values):
            print(
                "surveillanceqc: subset check disabled because subset_basis is absent",
                file=sys.stderr,
            )
        report = (
            check_csv(args.csv, cfg)
            if mode == "check"
            else compare_csv(
                args.csv, args.second, cfg, annual_period=getattr(args, "annual_period", None)
            )
        )
    except (ValueError, OSError, UnicodeError) as error:
        print(f"surveillanceqc: {error}", file=sys.stderr)
        return 2
    if args.format == "json":
        output = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    elif args.format == "html":
        output = render_html(report)
    else:
        output = render_text(report) if mode == "check" else render_comparison(report)
    try:
        if args.output:
            with args.output.open("x", encoding="utf-8", newline="") as destination:
                destination.write(output)
        elif hasattr(sys.stdout, "buffer") and not sys.stdout.isatty():
            sys.stdout.buffer.write(output.encode("utf-8"))
            sys.stdout.buffer.flush()
        else:
            sys.stdout.write(output)
    except (OSError, UnicodeError) as error:
        print(f"surveillanceqc: {error}", file=sys.stderr)
        return 2
    return int(
        bool(
            not report["analysis_complete"]
            or report["summary"]["error"]
            or (args.fail_on == "warning" and report["summary"]["warning"])
        )
    )

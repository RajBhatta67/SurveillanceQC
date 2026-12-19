"""CSV validation with explicit assumptions and deterministic JSON-ready reports."""

import csv
import hashlib
import io
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from decimal import Decimal, InvalidOperation
from itertools import pairwise
from pathlib import Path

from ._version import __version__


@dataclass(frozen=True)
class Config:
    country: str = "country"
    period: str = "period"
    counts: tuple[str, ...] = ("total_cases", "lab_confirmed")
    frequency: str = "month"
    key_columns: tuple[str, ...] = ()
    missing_tokens: tuple[str, ...] = ()
    lab: str = "lab_confirmed"
    total: str = "total_cases"
    subset_basis: str | None = None
    missing_by_column: dict[str, tuple[str, ...]] | None = None
    year_column: str | None = None
    month_column: str | None = None

    @property
    def period_columns(self):
        return (self.year_column, self.month_column) if self.year_column else (self.period,)

    def __post_init__(self):
        if self.frequency not in ("month", "year"):
            raise ValueError("frequency must be month or year")
        if self.year_column is not None or self.month_column is not None:
            if (
                not self.year_column
                or not self.month_column
                or self.frequency != "month"
                or self.period != "period"
            ):
                raise ValueError(
                    "Specify both year_column and month_column for monthly data without a separate period mapping"
                )
        columns = (self.country, *self.period_columns, *self.key_columns, *self.counts)
        for name, markers in (self.missing_by_column or {}).items():
            if (
                name not in columns
                or not isinstance(markers, (tuple, list))
                or not all(isinstance(t, str) for t in markers)
            ):
                raise ValueError(f"Invalid missing markers or unknown column: {name}")
        if not self.counts or any(not c.strip() for c in columns):
            raise ValueError("configure at least one count and nonempty column names")
        if len(set(columns)) != len(columns):
            raise ValueError("key, period, and count columns must be distinct")
        if self.subset_basis is not None:
            if not self.subset_basis.strip():
                raise ValueError("subset_basis must explain the shared scope and subset definition")
            if self.lab == self.total or not {self.lab, self.total} <= set(self.counts):
                raise ValueError("subset columns must be distinct configured count columns")


def _period_index(value: str, frequency: str) -> int | None:
    pattern = r"[0-9]{4}-[0-9]{2}" if frequency == "month" else r"[0-9]{4}"
    if not re.fullmatch(pattern, value):
        return None
    year = int(value[:4])
    if not 1 <= year <= 9999:
        return None
    if frequency == "year":
        return year
    month = int(value[5:])
    return year * 12 + month - 1 if 1 <= month <= 12 else None


def _format_period(index: int, frequency: str) -> str:
    if frequency == "year":
        return f"{index:04d}"
    year, month = divmod(index, 12)
    return f"{year:04d}-{month + 1:02d}"


def check_csv(path: str | Path, config: Config | None = None) -> dict:
    """Read UTF-8 CSV without writing to it. Row numbers are CSV record ordinals.

    OSError/UnicodeError are operational failures handled by the CLI. Malformed
    CSV and schema problems are findings. Blank physical lines are ignored by csv.
    """
    return _audit(path, config or Config())


def _audit(path, cfg, collect=None):
    """Optionally collect validated rows from the same bytes that were hashed."""
    raw = Path(path).read_bytes()
    findings = []
    report = {
        "report_version": "1.2",
        "tool_version": __version__,
        "source": {"name": Path(path).name, "sha256": hashlib.sha256(raw).hexdigest()},
        "config": asdict(cfg),
        "rows_read": 0,
        "analysis_complete": True,
        "subset_check": "enabled_by_user"
        if cfg.subset_basis is not None
        else "skipped_no_definition",
        "subset_coverage": None,
        "findings": findings,
    }
    subset_rows_compared = 0
    if not cfg.year_column:
        report["config"].pop("year_column")
        report["config"].pop("month_column")
    subset_rows_not_compared = 0

    def add(code, severity, message, rows=(), columns=(), **context):
        if collect is not None and code == "MISSING_COUNT":
            collect.missing[columns[0]] += 1
            return
        findings.append(
            dict(
                code=code,
                severity=severity,
                message=message,
                rows=list(rows),
                columns=list(columns),
                context=context,
            )
        )

    def finish():
        if cfg.subset_basis is not None:
            if subset_rows_not_compared or not subset_rows_compared:
                report["analysis_complete"] = False
            report["subset_coverage"] = {
                "rows_compared": subset_rows_compared,
                "rows_not_compared": subset_rows_not_compared,
                "complete": report["analysis_complete"]
                and subset_rows_compared > 0
                and subset_rows_not_compared == 0,
            }
        report["summary"] = {
            s: sum(f["severity"] == s for f in findings) for s in ("error", "warning")
        }
        return report

    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    try:
        header = next(reader, None)
        if not header:
            add("EMPTY_FILE", "error", "No CSV header found.")
            report["analysis_complete"] = False
            return finish()
        duplicates = [c for c, n in Counter(header).items() if n > 1]
        if duplicates or any(not c.strip() for c in header):
            add(
                "INVALID_HEADER",
                "error",
                "Headers must be nonempty and unique.",
                columns=duplicates,
            )
            report["analysis_complete"] = False
            return finish()
        required = (cfg.country, *cfg.period_columns, *cfg.key_columns, *cfg.counts)
        absent = [c for c in required if c not in header]
        if absent:
            add(
                "MISSING_COLUMNS",
                "error",
                "Required configured columns are absent.",
                columns=absent,
            )
            report["analysis_complete"] = False
            return finish()
        keys = {}
        groups = defaultdict(set)
        uncertain = set()
        normalized_keys = {}
        markers = cfg.missing_by_column or {}
        missing = {}
        for col in required:
            defaults = cfg.missing_tokens if col in (*cfg.counts, *cfg.period_columns) else ()
            missing[col] = {"", *(t.strip() for t in markers.get(col, defaults))}
        for row_number, cells in enumerate(reader, start=2):
            report["rows_read"] += 1
            if len(cells) != len(header):
                report["analysis_complete"] = False
                if cfg.subset_basis is not None:
                    subset_rows_not_compared += 1
                add(
                    "ROW_WIDTH",
                    "error",
                    "Record has a different field count from the header.",
                    [row_number],
                    expected=len(header),
                    actual=len(cells),
                )
                continue
            row = dict(zip(header, cells, strict=True))
            group_columns = (cfg.country, *cfg.key_columns)
            key_valid = True
            for col in group_columns:
                if row[col].strip() in missing[col]:
                    add("MISSING_KEY", "error", "Record identity is missing.", [row_number], [col])
                    key_valid = False
                elif row[col] != row[col].strip():
                    add(
                        "KEY_WHITESPACE",
                        "warning",
                        "Key has outer whitespace; identity uses exact text.",
                        [row_number],
                        [col],
                    )
            absent_period = [c for c in cfg.period_columns if row[c].strip() in missing[c]]
            if cfg.year_column:
                month = row[cfg.month_column]
                value = (
                    f"{row[cfg.year_column]}-{month.zfill(2)}"
                    if re.fullmatch("[0-9]{1,2}", month)
                    else ""
                )
            else:
                value = row[cfg.period]
            period = None if absent_period else _period_index(value, cfg.frequency)
            if absent_period:
                add(
                    "MISSING_PERIOD",
                    "error",
                    "Reporting period is missing.",
                    [row_number],
                    absent_period,
                )
            elif period is None:
                add(
                    "INVALID_PERIOD",
                    "error",
                    "Expected a four-digit year and month 1 to 12."
                    if cfg.year_column
                    else "Period must be YYYY-MM (month) or YYYY (year), as configured.",
                    [row_number],
                    cfg.period_columns,
                )
            group = tuple(row[c] for c in group_columns)
            if not key_valid or period is None:
                report["analysis_complete"] = False
                if key_valid:
                    uncertain.add(group)
            else:
                canonical = tuple(unicodedata.normalize("NFC", part) for part in group)
                original, first = normalized_keys.setdefault(canonical, (group, row_number))
                if original != group:
                    add(
                        "KEY_UNICODE_VARIANT",
                        "warning",
                        "Equivalent Unicode spellings have distinct raw keys.",
                        [first, row_number],
                        group_columns,
                    )
                key = (*group, period)
                raw_counts = tuple(row[c] for c in cfg.counts)
                if key in keys:
                    first_record, first_counts = keys[key]
                    add(
                        "DUPLICATE_KEY",
                        "error",
                        "Repeated configured identity and reporting period; review strata or revisions.",
                        [first_record, row_number],
                        [*group_columns, *cfg.period_columns],
                        differing_count_tokens=[
                            col
                            for col, old, new in zip(
                                cfg.counts, first_counts, raw_counts, strict=True
                            )
                            if old != new
                        ],
                    )
                else:
                    keys[key] = row_number, raw_counts
                groups[group].add(period)
            numbers = {}
            for col in cfg.counts:
                text = row[col].strip()
                if text in missing[col]:
                    add(
                        "MISSING_COUNT",
                        "warning",
                        "Count is missing; no zero was substituted.",
                        [row_number],
                        [col],
                    )
                    continue
                try:
                    # Decimal avoids float rounding for large integral counts.
                    if not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?", text):
                        raise InvalidOperation
                    number = Decimal(text)
                    if not number.is_finite() or number != number.to_integral_value():
                        raise InvalidOperation
                except InvalidOperation:
                    add(
                        "INVALID_COUNT",
                        "error",
                        "Count must be a finite whole number; rates and separators are unsupported.",
                        [row_number],
                        [col],
                    )
                    continue
                if number < 0:
                    add(
                        "NEGATIVE_COUNT",
                        "error",
                        "Count is negative under the configured count schema.",
                        [row_number],
                        [col],
                    )
                else:
                    numbers[col] = number
            if collect is not None and key_valid and period is not None:
                for col in cfg.counts:
                    if row[col].strip() in missing[col]:
                        numbers[col] = None
                collect.rows.setdefault(
                    (*group, _format_period(period, cfg.frequency)), (row_number, numbers)
                )
            if cfg.subset_basis is not None:
                if (
                    key_valid
                    and period is not None
                    and numbers.get(cfg.lab) is not None
                    and numbers.get(cfg.total) is not None
                ):
                    subset_rows_compared += 1
                    if numbers[cfg.lab] > numbers[cfg.total]:
                        add(
                            "SUBSET_EXCEEDS_TOTAL",
                            "error",
                            "Lab count exceeds total under the user-declared subset definition.",
                            [row_number],
                            [cfg.lab, cfg.total],
                        )
                else:
                    subset_rows_not_compared += 1
        # Warn only about interior gaps within each observed group, not unobserved
        # countries, leading/trailing periods, or an assumed global date range.
        for group, periods in sorted(groups.items()):
            ordered = sorted(periods)
            for previous, current in pairwise(ordered):
                if current - previous > 1:
                    add(
                        "POSSIBLE_PERIOD_GAP" if group in uncertain else "PERIOD_GAP",
                        "warning",
                        "Rejected dates may account for this gap."
                        if group in uncertain
                        else "No valid record covers these periods. Confirm the reporting schedule.",
                        columns=[*group_columns, *cfg.period_columns],
                        group=dict(zip(group_columns, group, strict=True)),
                        first_missing=_format_period(previous + 1, cfg.frequency),
                        last_missing=_format_period(current - 1, cfg.frequency),
                        missing_period_count=current - previous - 1,
                    )
        if report["rows_read"] == 0:
            report["analysis_complete"] = False
            add("NO_OBSERVATIONS", "warning", "Header exists but there are no observations.")
    except csv.Error:
        add("MALFORMED_CSV", "error", "CSV parsing failed; findings before this point are partial.")
        report["analysis_complete"] = False
    return finish()

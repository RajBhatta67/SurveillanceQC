"""Compare keyed snapshots or check annual zeros against monthly evidence."""

from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace

from .checks import _audit


@dataclass
class _Index:
    rows: dict = field(default_factory=dict)
    missing: Counter = field(default_factory=Counter)


def _read(path, config):
    index = _Index()
    audit = _audit(path, config, index)
    audit["missing_by_count"] = dict(index.missing)
    audit["summary"]["warning"] += index.missing.total()
    return index.rows, audit


def transition(old, new):
    if old == new:
        return None
    if old is None:
        return "missing_to_zero" if new == 0 else "missing_to_count"
    if new is None:
        return "zero_to_missing" if old == 0 else "count_to_missing"
    return "revised_up" if new > old else "revised_down"


def _changes(old, new, counts, stats):
    for key in sorted(old.keys() | new.keys()):
        i, before = old.get(key, (None, {}))
        j, after = new.get(key, (None, {}))
        location = dict(key=key, left_record=i, right_record=j)
        if i is None or j is None:
            yield dict(location, kind="added" if i is None else "removed")
            continue
        stats["shared_keys"] += 1
        for col in counts:
            if col not in before or col not in after:
                stats["skipped_cells"] += 1
                yield dict(location, column=col, kind="invalid_operand")
                continue
            stats["compared_cells"] += 1
            a, b = before[col], after[col]
            kind = transition(a, b)
            if kind:
                yield dict(
                    location,
                    column=col,
                    kind=kind,
                    old=None if a is None else str(a),
                    new=None if b is None else str(b),
                )


def _zeros(months, years, counts, stats):
    grouped = defaultdict(list)
    for key, (record, values) in months.items():
        grouped[(*key[:-1], key[-1][:4])].append((key[-1], record, values))
    for key, (record, annual) in sorted(years.items()):
        for col in counts:
            if annual.get(col) != 0:
                continue
            stats["annual_zeros"] += 1
            rows = sorted(grouped.get(key, []))
            observed = [month for month, _, v in rows if v.get(col) is not None]
            positive = [i for _, i, v in rows if v.get(col) is not None and v[col] > 0]
            invalid = [i for _, i, v in rows if col not in v]
            if invalid:
                kind = "invalid_monthly_evidence"
            elif positive:
                kind = "positive_month_against_zero"
            elif not observed:
                kind = "zero_without_observations"
            elif len(observed) < 12:
                kind = "zero_partial_coverage"
            else:
                stats["fully_supported_zeros"] += 1
                continue
            yield dict(
                key=key,
                column=col,
                kind=kind,
                right_record=record,
                months_present=len(rows),
                observed_months=observed,
                positive_records=positive,
                invalid_records=invalid,
            )


def compare_csv(left, right, config, *, annual_period=None):
    """Return a deterministic report. For zero audits supply monthly then annual."""
    zero_mode = annual_period is not None
    other = config
    if zero_mode:
        if config.frequency != "month":
            raise ValueError("Annual zero checks need monthly data first")
        markers = {
            k: v
            for k, v in (config.missing_by_column or {}).items()
            if k not in config.period_columns or k == annual_period
        }
        other = replace(
            config,
            period=annual_period,
            frequency="year",
            year_column=None,
            month_column=None,
            missing_by_column=markers,
        )
    old, a = _read(left, config)
    new, b = _read(right, other)
    audits = [a, b]
    blocked = (
        any(
            f["severity"] == "error"
            and f["code"] not in {"INVALID_COUNT", "NEGATIVE_COUNT", "SUBSET_EXCEEDS_TOTAL"}
            for audit in audits
            for f in audit["findings"]
        )
        or not old
        or not new
    )
    stats = (
        dict(annual_zeros=0, fully_supported_zeros=0)
        if zero_mode
        else dict(shared_keys=0, compared_cells=0, skipped_cells=0)
    )
    operation = _zeros if zero_mode else _changes
    events = [] if blocked else list(operation(old, new, config.counts, stats))
    kinds = Counter(e["kind"] for e in events)
    complete = not blocked and all(audit["analysis_complete"] for audit in audits)
    if zero_mode:
        complete &= not any(
            kinds[k]
            for k in (
                "invalid_monthly_evidence",
                "zero_without_observations",
                "zero_partial_coverage",
            )
        )
    else:
        complete &= not (kinds["added"] or kinds["removed"] or stats["skipped_cells"])
    summary = {s: sum(audit["summary"][s] for audit in audits) for s in ("error", "warning")}
    summary["error"] += kinds["positive_month_against_zero"]
    summary["warning"] += len(events) - kinds["positive_month_against_zero"]
    return dict(
        report_version="1.0",
        tool_version=a["tool_version"],
        mode="annual_zeros" if zero_mode else "compare",
        inputs=audits,
        blocked=blocked,
        analysis_complete=complete,
        summary=summary,
        coverage=stats,
        event_counts=dict(sorted(kinds.items())),
        events=events,
    )


def render_comparison(report):
    a, b = report["inputs"]
    lines = [
        f"SurveillanceQC · {report['mode']} · {a['source']['name']} → {b['source']['name']}",
        f"Analysis complete: {report['analysis_complete']} | Alignment blocked: {report['blocked']}",
    ]
    for audit in (a, b):
        lines.append(
            f"{audit['source']['name']} · {audit['rows_read']} rows · {audit['summary']} · missing counts {audit['missing_by_count']}"
        )
        for f in audit["findings"]:
            lines.append(f"{f['code']} {f['rows']} {f['columns']} {f['message']}")
    lines.extend([str(report["coverage"]), str(report["event_counts"])])
    for e in report["events"]:
        lines.append(" | ".join(f"{k}={v}" for k, v in e.items()))
    return "\n".join(lines) + "\n"

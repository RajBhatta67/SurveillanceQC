"""Reproduce the external count-series checks documented in docs/VALIDATION.md."""

import argparse
import csv
import hashlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory

from surveillanceqc.checks import Config, check_csv
from surveillanceqc.compare import compare_csv

DIGESTS = {
    "USAccDeaths.csv": "7eb8927b29341a5abe4420a278e4e21100af1a14212d700a0f296f7462377b29",
    "fdeaths.csv": "c083d7adc92229e249a64b3f5f896daf087851c076c4c57633181dd048bcd19c",
    "ldeaths.csv": "01b316c6e5c2302f7b27270d615a9a9cbf0e849f09a590f06cbb530e5cef00a2",
    "mdeaths.csv": "9caa553d91173696f77c49462d7ee1042ced51ab10039ad51e8a6354ceb0be27",
}
CFG = Config(counts=("count",))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(directory, name, start):
    raw = (directory / name).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == DIGESTS[name], f"Unexpected file digest for {name}")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    require(len(rows) == 72, f"Unexpected length in {name}")
    values = []
    for i, row in enumerate(rows):
        require(
            int(row["rownames"]) == i + 1 and abs(float(row["time"]) - (start + i / 12)) < 1e-8,
            f"Unexpected calendar in {name}",
        )
        values.append(int(row["value"]))
    return values


def write(path, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["country", "period", "count"])
        writer.writerows(rows)
    return path


def calendar(country, start, values):
    return [
        (country, f"{start + i // 12}-{1 + i % 12:02}", value) for i, value in enumerate(values)
    ]


def verify(uk, male, female, us, root):
    combined = [a + b for a, b in zip(male, female, strict=True)]
    require(uk == combined, "UK component totals differ")
    left = write(root / "total.csv", calendar("UK", 1974, uk))
    right = write(root / "combined.csv", reversed(calendar("UK", 1974, combined)))
    report = compare_csv(left, right, CFG)
    require(
        report["analysis_complete"]
        and report["coverage"]["compared_cells"] == 72
        and not report["events"]
        and not any(report["summary"].values()),
        "Unexpected UK comparison",
    )
    rows = calendar("US", 1973, us)
    original = write(root / "original.csv", rows)
    baseline = check_csv(original, CFG)
    require(
        baseline["rows_read"] == 72 and baseline["analysis_complete"] and not baseline["findings"],
        "Unexpected US baseline",
    )
    changed = rows.copy()
    for i, value in enumerate((us[0] + 1, us[1] - 1, None, -1)):
        changed[i] = ("US", rows[i][1], value)
    del changed[4]
    revised = write(root / "changed.csv", changed)
    diff = compare_csv(original, revised, CFG)
    expected = ["revised_up", "revised_down", "count_to_missing", "invalid_operand", "removed"]
    require(
        [(e["key"][-1], e["kind"]) for e in diff["events"]]
        == [(f"1973-0{i}", kind) for i, kind in enumerate(expected, 1)]
        and not diff["analysis_complete"],
        "Unexpected revision evidence",
    )
    require(
        {f["code"] for f in diff["inputs"][1]["findings"]} == {"NEGATIVE_COUNT", "PERIOD_GAP"},
        "Unexpected input findings",
    )
    annual = write(root / "zero.csv", [("US", "1973", 0)])
    zeros = compare_csv(original, annual, CFG, annual_period="period")
    require(
        zeros["event_counts"] == {"positive_month_against_zero": 1}
        and zeros["events"][0]["positive_records"] == list(range(2, 14)),
        "Missing annual conflict",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    uk, male, female = [
        read(args.directory, name + ".csv", 1974) for name in ("ldeaths", "mdeaths", "fdeaths")
    ]
    us = read(args.directory, "USAccDeaths.csv", 1973)
    with TemporaryDirectory() as directory:
        verify(uk, male, female, us, Path(directory))
    print(
        f"PASS | UK 72 matched months ({sum(uk):,}) | US 72 clean months ({sum(us):,}) | 5 simulated changes | 1 simulated annual conflict"
    )


if __name__ == "__main__":
    main()

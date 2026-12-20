# Review changes between releases

Start with the [synthetic examples](../examples/revisions/) and the commands in
the [README](../README.md). Download demo.html and open it in a browser.
A missing value becomes zero for A in January. In February the reverse happens.
B has one downward and one upward revision.

## Choose the unit of comparison

Use the same column names, case definitions, units, scope and calendar in both
files. Specify --country and repeat --key-column for each stratum and --count
for each measure. Keys match exactly. Choose --year-column year --month-column
month for separate monthly fields (1 and 01 identify the same month), or
--period period for YYYY-MM. For two annual releases use --frequency year
and a YYYY period. Blank counts are missing. Declare other markers explicitly.

- **compare OLD NEW** matches keys regardless of row order. An added or removed
  key generates one event for the record. Shared keys generate events per
  changed field. Numeric equivalents compare equal. The report distinguishes
  missing, zero and positive counts. Invalid operands are skipped and flagged.
- **zeros MONTHLY ANNUAL** uses --annual-period year by default. Only annual
  fields with a valid zero are eligible. Check coverage.annual_zeros for the
  denominator. Within each key and field, invalid monthly counts take precedence
  and positive record numbers remain visible. Otherwise a positive month is a
  conflict. With no positives, 12 observed monthly zeros support the annual
  value, 1–11 give partial coverage and zero observations need source review.
  months_present distinguishes absent records from present rows with blank or
  marked values. The tool never fills gaps. Verify reporting schedules and
  definitions before interpreting conflicts.

Both commands read each file once and index it in memory. Record numbers count
the header as 1. Ambiguous keys, structural errors and empty inputs block
alignment. Missing count warnings are grouped per field in the input audits.
Each change adds a warning. A positive month against an annual zero adds an
error. Exit 1 means errors, incomplete coverage or warnings with --fail-on
warning. Exit 2 means a usage or operational failure. Output paths must be new.
HTML embeds the report, including filenames, keys and evidence. Review it before
sharing. All three modes support JSON, text and offline HTML.

## Reproduce the public-data check

Download cases_month.csv and cases_year.csv from the
[TidyTuesday June 24, 2025 archive](https://github.com/rfordatascience/tidytuesday/tree/main/data/2025/2025-06-24)
into a working directory. Run the installed development version there.

```sh
surveillanceqc zeros cases_month.csv cases_year.csv --country iso3 --year-column year --month-column month --count measles_total --count rubella_total --missing-token NA --output zeros.json
```

Expect exit 1. The full snapshot has 22,780 monthly rows, 2,382 annual rows
and six negative monthly cells across the two selected fields. Among 1,879
annual zeros, 261 have twelve monthly zeros, 370 have partial coverage and
1,248 have no observed monthly value for that field.

For the historical 2012–2024 window, the last category includes **1,137 of
1,159 rubella zeros** and **10 of 580 measles zeros**. These are country-year
counts. Missing monthly evidence alone cannot establish that an annual value
is incorrect or explain how it was produced.

```python
import csv
import json
from collections import Counter

with open("zeros.json", encoding="utf-8") as source:
    report = json.load(source)
assert not report["blocked"]
for entry in report["inputs"]:
    print(entry["source"])
missing = Counter(
    e["column"]
    for e in report["events"]
    if e["kind"] == "zero_without_observations" and "2012" <= e["key"][-1] <= "2024"
)
with open("cases_year.csv", encoding="utf-8-sig", newline="") as source:
    totals = Counter(
        col
        for row in csv.DictReader(source)
        if "2012" <= row["year"] <= "2024"
        for col in ("rubella_total", "measles_total")
        if row[col] == "0"
    )
print(missing, totals)
```

SHA-256 of the files used here, in monthly then annual order

```text
99592b21eca046c6feb8aba2b54413ddb20111337f970dc2e189b31f92b80105
014c327a182417310f10e80f443653ad6ca8696424c93296ee7e9eda561ce5ff
```

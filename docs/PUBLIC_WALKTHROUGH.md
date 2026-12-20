# Reproduce a public-data audit

This walkthrough needs only the repository and Python 3.11+. It uses three
CDC annual measles totals; it does not require the private research handoff.
Read [the provenance and transcription ledger](../examples/cdc_measles/README.md)
before interpreting the example. The frozen counts are 121 (2022), 59 (2023),
and 285 (2024). These are reported cases, not a lab-versus-total comparison.

## Run from the repository root

Install in a virtual environment using the root README, then run:

```sh
python -m surveillanceqc examples/cdc_measles/annual.csv --config examples/cdc_measles/schema.toml --format text
python -m surveillanceqc examples/cdc_measles/annual.csv --config examples/cdc_measles/schema.toml > cdc-report.json
```

Both commands exit 0. The text report contains:

```text
3 records; 0 error(s); 0 warning(s)
Analysis complete: True
Subset check: skipped_no_definition
```

Compare `cdc-report.json` with the checked-in
[`report.json`](../examples/cdc_measles/report.json): the files should match
byte for byte for this candidate version. `source.sha256` identifies the exact
local input bytes. A changed checksum means a different input, not necessarily
bad data; compare the inputs and provenance before drawing conclusions.

## Interpret the result

The checker found unique country/year identities, parseable annual periods,
nonnegative whole counts, and no interior year gaps in this three-record slice.
The change from 59 to 285 is not flagged: increases are not schema violations.
No subset check ran. A clean result cannot establish reporting completeness,
case ascertainment, accuracy of source classification, or causal explanations.
The tool also cannot verify that the manual transcription matches CDC; that
requires comparing the ledger to the cited source independently.

## See a finding without changing CDC observations

Use the separate, deliberately flawed synthetic fixture:

```sh
python -m surveillanceqc examples/synthetic_issues.csv --config examples/schema.toml --format text
```

This exits 1 with 4 errors and 2 warnings. At record 6, `total_cases` is negative;
the report identifies `NEGATIVE_COUNT` and suggests checking whether an adjustment
explains it. Retain the value and investigate its definition. Do not replace it
with zero just to make the checker pass. Missing counts and missing periods are
different findings; absence never creates an inferred zero.

## Use your dataset

Copy the TOML schema to a new file and map your actual headers. Add every stratum
to `key_columns`; choose the documented frequency and missing markers. Enable
subset checking only when you can document the shared population, disease,
period and subset definition. Keep the original CSV and export reports under a
different name. Exit 2 means an operational/config error, not a completed audit.

Automated integration tests rerun both examples and compare the public report
with the frozen expected result. This checks reproducibility, not CDC accuracy.

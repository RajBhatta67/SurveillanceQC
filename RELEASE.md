# SurveillanceQC 0.1.1rc2 — GitHub prerelease

[Download the release](https://github.com/RajBhatta67/SurveillanceQC/releases/tag/v0.1.1rc2)
or [run the browser demo](https://surveillanceqc.rare-goose-9886.chatgpt.site).

## Changes since the first preview

- Read TOML schemas and separate monthly year and month fields.
- Compare snapshots by key, distinguish missing values from zero, and
  trace changed fields back to source record numbers.
- Inspect the monthly evidence behind annual zeros. Partial coverage and
  absent observations are flagged separately from positive counts.
- Filter and sort self-contained HTML reports offline. Export the full JSON
  even when filters are active. Review identifiers before sharing reports.
- Improve handling of invalid inputs and incomplete research-handoff checks.

## Try the candidate

Use Python 3.11 or later in a clean virtual environment at the repository root.
Python 3.10 users of the first preview will need a newer interpreter.

```sh
python -m pip install .
surveillanceqc --version
surveillanceqc examples/synthetic_valid.csv --format text
surveillanceqc compare examples/revisions/before.csv examples/revisions/after.csv --config examples/revisions/schema.toml --format html --output review.html
```

Expect 0.1.1rc2, four clean records, and an offline report showing four
changed values. Choose a fresh output filename on subsequent runs.
Existing single-file JSON consumers should keep using the single-file command.
The new paired reports have their own versioned structure. Exit 1 can signal
incomplete coverage. Inspect the report before drawing conclusions.

Read the [public checks](docs/VALIDATION.md), [annual evidence](docs/REVISIONS.md)
and [release checklist](docs/RELEASE_REVIEW.md). These examples test software
behavior. They cannot establish surveillance completeness or accuracy.

---

# SurveillanceQC v0.1.1rc1 — first public preview

Published as a GitHub prerelease on October 27, 2026. Tag: `v0.1.1rc1` at
commit `91f29e2`. Source code is public on GitHub under MIT. No PyPI release was
made.

SurveillanceQC is a small Python CLI for checking aggregate surveillance count
CSVs before analysis. It produces JSON findings or a readable summary for schema
problems, invalid/negative counts, duplicate identities, invalid periods, missing
observations and interior reporting gaps. A lab-confirmed-versus-total check is
available only with an explicit user-supplied subset rationale.

Inputs remain unchanged; missing values are not imputed as zero. The optional
local research-handoff audit uses explicit workbook-header mappings, preserves
invalid numeric tokens and marks dependent checks incomplete when needed.

Validation: all 48 tests passed from source and against a newly built, installed
wheel on Python 3.12. Local execution used Python 3.12.14; workbook regression
tests used openpyxl 3.1.5. Package metadata requires Python 3.10+, but Python 3.10,
3.11 and all other versions are unverified.

This preview includes source code, tests, documentation and synthetic examples.
It excludes research datasets, workbooks, manuscripts, notebooks and full research
audit reports. Errors indicate violations of a configured contract, not proven
source-agency errors. This is not a validated public-health tool; passing checks
does not establish surveillance accuracy or completeness, and no adoption or
impact is claimed. Code and software documentation are MIT licensed; upstream datasets are excluded.

Install from the repository root with `python -m pip install .`, then run:

```sh
python -m surveillanceqc examples/synthetic_valid.csv --format text
```

Expected: 4 records, 0 errors, 0 warnings. See README.md for full instructions
and limitations. This file records the published rc1 notes; current development
changes are documented in CHANGELOG.md.

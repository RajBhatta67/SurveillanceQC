# SurveillanceQC

A small Python command-line tool for checking aggregate infectious-disease
surveillance count CSVs before analysis. It reports findings against an explicit
schema and leaves the input unchanged.

[**Open the browser checker**](https://rajbhatta67.github.io/SurveillanceQC/) · [GitHub prerelease v0.1.1rc2](https://github.com/RajBhatta67/SurveillanceQC/releases/tag/v0.1.1rc2)

[PyPI](https://pypi.org/project/surveillanceqc/0.1.1rc2/) · [Two case studies](docs/RESEARCHER_GUIDE.md) · [Public feedback](https://github.com/RajBhatta67/SurveillanceQC/issues/new?template=feedback.yml) · [Report a bug](https://github.com/RajBhatta67/SurveillanceQC/issues/new?template=bug.yml)

## Try it in a minute

1. Select **Run sample check** to audit three historical US measles counts from the [CDC snapshot](examples/cdc_measles/README.md).
2. Select **Simulate missing 2023 count**. The warning points to record 3. The year is still present, so the calendar has no gap.
3. Restore the original sample or download the report. The simulated change never alters the source.

The browser version processes one UTF-8 CSV locally, up to 10 MB, 100,000
records and 100 columns. Use aggregate data only. Browser checks use decimal
whole counts and one optional additional key. The Python CLI supports more
schemas, subset checks and paired files. It requires Python 3.11 or later.

## Compare releases and review annual zeros

Run these commands from the repository root after installation.

```sh
surveillanceqc compare examples/revisions/before.csv examples/revisions/after.csv --config examples/revisions/schema.toml --format html --output changes.html
surveillanceqc zeros examples/revisions/after.csv examples/revisions/annual.csv --config examples/revisions/schema.toml --format text
```

Open `changes.html` locally to search, sort and export the underlying JSON.
The second example intentionally exits 1. One annual zero conflicts with
positive monthly counts and two have incomplete evidence.
See [methods and public-data results](docs/REVISIONS.md).
Download the [offline demo](examples/revisions/demo.html) and open it locally.
Choose a category bar to narrow the table. Warnings count individual missing
cells, which the comparison table groups by field and file.

See the [independent count checks](docs/VALIDATION.md) and
[release notes](RELEASE.md) for the validation results and limitations.

## Cite the Python release

Bhatta, R. (2026). *SurveillanceQC: Quality checks for aggregate disease surveillance data* (Version 0.1.1rc2) [Computer software]. Zenodo. [https://doi.org/10.5281/zenodo.25461348](https://doi.org/10.5281/zenodo.25461348). See [CITATION.cff](CITATION.cff) for reference managers. Cite your data source separately.

## Install

For the published prerelease, run `python -m pip install surveillanceqc==0.1.1rc2`.

From the repository root, preferably in a virtual environment:

```sh
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install .
```

The core CLI has no third-party runtime dependencies and makes no network
requests while checking data. `surveillanceqc` and `python -m surveillanceqc`
invoke the same CLI. This candidate is installed from source; no PyPI release
is claimed.

## Try the synthetic example

For a real public-data example requiring no private files, follow the
[CDC audit walkthrough](docs/PUBLIC_WALKTHROUGH.md). It includes a frozen
three-year transcription, provenance, a reusable schema, and expected JSON.

```sh
python -m surveillanceqc examples/synthetic_valid.csv --format text
```

Expected output:

```text
SurveillanceQC 0.1.1rc2 — synthetic_valid.csv
4 records; 0 error(s); 0 warning(s)
Analysis complete: True
Subset check: skipped_no_definition
Record numbers include the header as record 1; multiline cells count as one record.
Findings assess the configured schema; they do not validate surveillance accuracy.
```

Default columns are `country,period,total_cases,lab_confirmed`; monthly periods
use `YYYY-MM`. Counts must be finite, nonnegative whole numbers. For another
schema, map columns explicitly:

```sh
python -m surveillanceqc my.csv --country Country --period Year --frequency year --count Cases
```

For repeatable audits, save column mappings and missing-value markers in a TOML
schema and run `python -m surveillanceqc my.csv --config schema.toml --format text`.
See [the config reference](docs/USAGE.md#reusable-toml-schemas) and
[example schema](examples/schema.toml). Explicit CLI flags override the file.
Text reports include a suggested investigation for each finding.

Generate JSON findings from the deliberately flawed synthetic fixture:

```sh
python -m surveillanceqc examples/synthetic_issues.csv > report.json
```

This command intentionally exits **1**, with 4 errors and 2 warnings. Required
columns, invalid/negative counts, duplicate keys and invalid periods produce
errors. Missing counts and interior reporting gaps produce warnings. Exit **0**
requires complete analysis and no findings at the chosen threshold. Incomplete
analysis exits **1** even for a header-only input. **2** means usage/configuration,
file-access or encoding failure. Use `--fail-on warning` to include warnings in
the failure threshold. Use `--output report.json` to create a UTF-8 report
without overwriting an existing file.

To reproduce the bundled example reports with the synthetic subset definition:

```sh
python -m surveillanceqc examples/synthetic_issues.csv --subset-basis "Synthetic fixture: lab cases are included in total for the same fictional population, disease and month; see examples/README.md" > report-with-subset.json
python -m surveillanceqc examples/synthetic_issues.csv --subset-basis "Synthetic fixture: lab cases are included in total for the same fictional population, disease and month; see examples/README.md" --format text > summary-with-subset.txt
```

These commands intentionally exit **1**, with **5 errors and 2 warnings**.

## Definitions and limitations

- Blank cells remain missing. Use `--missing-token NA` for counts and periods.
  Configure identity markers explicitly via `missing_by_column` in TOML.
  Missing values are never automatically zero and data are never corrected.
- Lab-confirmed ≤ total is **off by default**. Enable with `--subset-basis
  "documented rationale and source"` only when definitions establish a subset
  for the same disease, population, period and release. The tool records your
  rationale; it does not verify it. Reports separately state how many rows were
  compared and how many could not be compared because operands were unusable.
- Periods are monthly or annual; daily dates, epidemiological weeks and mixed
  frequencies are unsupported. Configure all identity strata with `--key-column`.
- Gap warnings cover absent periods between observed endpoints. They cannot
  establish a full reporting roster, missing countries or leading/trailing gaps.
- Files and findings are held in memory. This targets small aggregate tables,
  not large case-level datasets. No geographic reconciliation or general WHO
  workbook adapter is provided.
- Errors are violations of the configured contract, not proven agency mistakes.
  Statistical patterns are not evidence that data are wrong. Passing checks does
  not establish accuracy, completeness, causal mechanisms or public-health validity.

Examples include synthetic fixtures and three attributed CDC annual totals.
Private research datasets, workbooks and full
research audit reports are excluded. No WHO affiliation, external validation,
adoption or impact is claimed.

## Tests and documentation

```sh
python -m pip install -e ".[audit]"
python -m unittest discover -s tests -v
```

The suite includes regression tests for the CLI, public examples and handoff audit.
GitHub Actions runs the same version matrix and separately
checks formatting, lint, at least 90% combined statement and branch coverage, package builds,
installed-wheel behavior, and package metadata. The optional audit extra installs
openpyxl 3.1.5; without it, three
workbook regression tests are skipped. The separate handoff audit uses files
supplied locally by the user.

See [usage](docs/USAGE.md), [design](docs/DESIGN.md),
[robustness fixes](docs/ROBUSTNESS_REVIEW.md), and the
[one-finding walkthrough](docs/WALKTHROUGH.md).

## License and development

Code and software documentation are available under the [MIT license](LICENSE).
This does not grant rights to upstream datasets or third-party material.

AI tools assisted with implementation, tests, documentation, and code review.
The project's research motivation comes from Raj Bhatta's measles/rubella analysis.


See [usage metrics](docs/USAGE_METRICS.md) for the weekly download summary and its limitations.

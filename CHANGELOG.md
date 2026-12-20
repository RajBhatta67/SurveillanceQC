# Changes

## 0.1.1rc2 — unreleased candidate

- Compare two releases by key, audit annual zeros against monthly records,
  read separate year and month columns and export interactive offline HTML.

- Add clickable charts, mobile detail cards and a review summary to offline reports.
- Add reproducible checks using historical UK and US count series.

- Require both verification lists to cover each requested handoff input.
- Report column drift and unmatched calendars. Compare annual totals only
  with twelve distinct months and usable operands.
- Mark empty subset coverage incomplete.

- Add a reproducible CDC public-data walkthrough with provenance and frozen output.
- Include TOML examples in source distributions.

- Support strict TOML schema files with explicit CLI override precedence.
- Add investigation guidance and record-number explanations to text reports.
- Add five schema/CLI integration tests.

- Add automated testing on Python 3.11–3.15 plus lint, formatting, a 90% branch-
  inclusive combined coverage floor, package-build, metadata, installed-wheel, and CLI smoke checks.
- Report subset-check coverage separately so unusable operands cannot be mistaken
  for rows that passed the comparison. JSON report schema advances to 1.2.
- Include skipped identities and unmatched keys in coverage. Report conditional
  lower bounds separately from full-year mismatches. Incomplete checks exit 1.
- Add column-specific missing markers, UTF-8 output, Unicode variant warnings,
  duplicate count-token details and a Windows CI job.
- Refuse partial annual reconciliation when any observed monthly operand is
  missing or invalid; missing values are never treated as zero.
- Reject missing, blank, or duplicate headers in the local research-handoff adapter.
- Use one package-version source, modern SPDX license metadata, Python 3.11+,
  current repository metadata, and clean build/ignore rules.
- Add regression tests and refresh generated synthetic reports.

## 0.1.1rc1 — published October 27, 2026

- Map workbook header labels explicitly to fields; CSV order no longer affects
  extraction. Validate unreviewed/duplicate headers rather than guessing.
- Preserve invalid numeric tokens in audit evidence. Guard eligibility, period
  conversion, alignment, numeric comparisons, reconciliation and residual checks.
- Report skipped operands/records and check completeness separately from core
  findings; incomplete audit execution returns 1. Keep missing distinct from invalid.
- Handle empty comparison inputs and a valid audit with no negative values.
- Add 12 regression tests (48 total) and a real-finding explanatory walkthrough.
- Existing handoff findings and workbook extraction checksum are unchanged.
- Core finding rules unchanged; report and package version advance to 0.1.1rc1.

Published as the first GitHub prerelease. It contains no bundled research datasets
and was not published to PyPI.

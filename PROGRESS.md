# SurveillanceQC handoff

Current development version: **0.1.1rc2**, an unreleased stabilization candidate.
The public `v0.1.1rc1` prerelease was published on GitHub on October 27, 2026;
there is no PyPI release. Code and software documentation use the MIT license.

## Completed

- Core Python package and CLI for explicit schema, count, monthly/annual period,
  duplicate, missingness, interior-gap, and optional documented subset checks.
- Six supplied research CSVs audited without changing the preserved handoff.
- Explicit workbook-header mappings and preservation of invalid numeric tokens.
- Incomplete comparisons are marked rather than silently using unusable operands.
- Public source, synthetic examples, documentation, tests, MIT license, and the
  `v0.1.1rc1` GitHub prerelease.
- Stabilization fixes now prevent partial annual sums when a monthly value is
  missing, expose core subset coverage, and reject malformed handoff headers.
- 52 tests pass locally on Python 3.11–3.15. CI covers the same range plus
  lint, formatting, a 90% branch-coverage floor, package building, metadata
  checks, installed-wheel tests, and a CLI smoke test.

## Resume

```sh
python -m pip install -e ".[audit,dev]"
ruff check .
ruff format --check .
python -m unittest discover -s tests -v
python -m coverage run --branch -m unittest discover -s tests -v
python -m coverage report --fail-under=90 --include="src/surveillanceqc/*,tools/check_research_handoff.py"
python -m build
python -m twine check dist/*
python -m surveillanceqc examples/synthetic_valid.csv --format text
```

For a permitted private handoff audit, use a new output directory:

```sh
python tools/check_research_handoff.py --handoff /path/to/extracted/handoff --output /path/to/NEW/output --verify-workbook
```

## Next release gate

1. Require all GitHub Actions jobs to pass on the stabilization pull request.
2. Review the rc2 diff and verify the generated synthetic reports byte-for-byte.
3. If the private research handoff is available and reuse is permitted, rerun the
   audit because stricter missing-operand reconciliation may change completeness
   counts even though source findings remain unchanged.
4. Choose between a second prerelease (`v0.1.1rc2`) and stable `v0.1.1`; do not
   publish to PyPI in the same step.

## Limits still open

Historical June 2025 WHO workbooks, the FTI cleaning/merge script, the original
September converter, and complete retrieval history remain unavailable. Exact
upstream dataset reuse terms remain unverified. No external adoption,
public-health validation, research acceptance, or impact is claimed. Findings
identify configured-contract violations; they do not prove incorrect source data
or a causal mechanism.

## Read next

README.md → docs/ROBUSTNESS_REVIEW.md → docs/WALKTHROUGH.md. Historical audit
inventory is in docs/RESEARCH_DATA_CHECK.md; current changes are in CHANGELOG.md.

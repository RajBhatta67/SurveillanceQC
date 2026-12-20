# SurveillanceQC handoff

The public GitHub prerelease is **0.1.1rc2**. The browser checker and
interactive CDC example are linked from README.md.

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
- CI covers Python 3.11–3.15 plus
  lint, formatting, a 90% combined coverage floor, package building, metadata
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

Verify distribution separately from GitHub release publication. Before
a stable release, review user feedback and rerun the private audit if the
handoff is available and reuse is permitted.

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

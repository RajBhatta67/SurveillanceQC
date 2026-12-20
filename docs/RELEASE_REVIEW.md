# Release review — 0.1.1rc2 stabilization

Source code is public at https://github.com/RajBhatta67/SurveillanceQC.
The owner approved adopting the proposed MIT license on October 26, 2026.
The `v0.1.1rc1` GitHub prerelease was published on October 27, 2026. No PyPI
package has been published.

Code and software documentation use LICENSE (MIT). Research datasets and
third-party material are outside this license grant. AI tools assisted with
implementation, tests, documentation, and review; see README.md.

The rc2 stabilization candidate adds regression coverage for subset-check
completeness, missing monthly operands during annual reconciliation, and malformed
handoff headers. CI is
configured for Python 3.11–3.15, lint, formatting, package builds, metadata,
installed-wheel tests, a 90% combined coverage floor, and a CLI smoke test.

The repository includes synthetic examples and a three-row public CDC example
with its expected report. Private research data, workbooks, notebooks, manuscripts and full research audit reports
are excluded. See RESEARCH_DATA_CHECK.md for the historical audit assessment.

Before publishing rc2 or a stable release, require passing CI and review the exact
target commit, generated reports, build artifacts, and release notes.
Verify reuse terms before adding any public research-data fixtures. A public
repository or release does not establish adoption or public-health impact.

## Candidate checklist

- Review the final diff after the stacked changes are integrated. Confirm
  the version in the CLI, package metadata, demo and draft notes agrees.
- Run the full CI matrix on that exact commit. Build from a clean checkout
  with `python -m build` and check both files with `python -m twine check dist/*`.
- Inspect the source archive for the validation script, docs and demo. Exclude
  private inputs, local reports, upstream downloads and credentials.
- Install the wheel in an empty environment. Run the commands in RELEASE.md
  from the extracted source archive, skipping the source install step. Compare
  review.html with examples/revisions/demo.html. Repeat the checks in
  [VALIDATION.md](VALIDATION.md) with the original downloads.
- Record the final commit and SHA-256 digests of both artifacts. Review the
  notes and choose a publication target before creating a tag or uploading.
  Any change to the final commit requires fresh verification.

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
handoff headers. The 52-test suite passes locally on Python 3.11–3.15. CI is
configured for the same range, lint, formatting, package builds, metadata,
installed-wheel tests, a 90% branch-coverage floor, and a CLI smoke test.

The repository contains code, tests, documentation and synthetic examples.
Research data, workbooks, notebooks, manuscripts and full real-data audit reports
are excluded. See RESEARCH_DATA_CHECK.md for the historical audit assessment.

Before publishing rc2 or a stable release, require passing CI and review the exact
target commit, generated reports, build artifacts, and release notes.
Verify reuse terms before adding any public research-data fixtures. A public
repository or release does not establish adoption or public-health impact.

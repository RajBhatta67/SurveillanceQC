# Interpreting usage

The [weekly report](https://github.com/RajBhatta67/SurveillanceQC/actions/workflows/downloads.yml) runs Mondays at 15:23 UTC and can also be run manually. Open a run summary to see PyPI Stats totals for overlapping daily, weekly and monthly windows. Missing data means unknown. Avoid adding the windows together. [PyPI Stats](https://pypistats.org/api/) excludes known mirrors by default. Repeat installations and automation can inflate counts.

For a local snapshot run `python tools/download_summary.py`. This sends a fixed public package name to PyPI Stats. It reads no user files.

The checker and CLI contain no analytics beacons. Hosting providers may log page requests. The GitHub feedback forms are optional, public and separate from data processing.

Keep a private tally of distinct external testers, reports that describe a real decision, and confirmed use in a research workflow. Count each tester once. Record where the evidence came from and request permission before attributing comments. Exclude project-team runs, automated tests, package downloads and page visits from adoption claims.

# Independent checks with historical monthly counts

These checks use two datasets outside the original measles and rubella project.
They exercise calendar alignment, count comparisons and evidence reporting.
The checks were run by the project team. They do not establish clinical validity,
source accuracy or performance on other reporting systems.

## Reproduce

Install SurveillanceQC from this checkout. Save these four CSV files unchanged
in a separate directory called `series`. The links point to the Rdatasets
CSV mirror. The verifier checks the SHA-256 of each download before parsing it.

- UK [combined](https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/datasets/ldeaths.csv), [male](https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/datasets/mdeaths.csv) and [female](https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/datasets/fdeaths.csv) series
- US [accidental deaths](https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/datasets/USAccDeaths.csv)

```sh
python tools/validate_series.py series
```

The verifier checks the monthly time coordinate against each row index before
creating YYYY-MM keys. All transformations occur in a temporary directory.
A changed digest stops the run. Check for altered line endings or an upstream
revision before interpreting a failure. The automated suite uses synthetic
inputs and requires no network access.

## Results

| Input | Check | Observed result |
| --- | --- | --- |
| UK, 1974–1979 | Add the two component series independently and compare with published totals in reverse row order | 72 of 72 months matched, 148,077 deaths across the combined series |
| US, 1973–1978 | Check original monthly calendar and counts | 72 months, 632,793 deaths, no findings |
| US, modified copy | Increase January 1973 by one, reduce February by one, blank March, set April to −1 and remove May | All five events matched the expected month and classification, including a skipped invalid operand and a gap |
| US, simulated annual record | Compare an artificial 1973 zero with original monthly counts | One conflict with all twelve positive monthly records identified |

The last two rows are deliberate test cases. No historical source reported
those simulated revisions. For evidence on actual missing values see the
[annual-zero walkthrough](REVISIONS.md).

## Provenance

The R datasets manuals describe [UK lung disease deaths](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/UKLungDeaths.html)
and [US accidental deaths](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/USAccDeaths.html).
They credit Diggle (1991), table A.3, and Brockwell and Davis (1991), respectively.
The CSV exports come from [Rdatasets](https://github.com/vincentarelbundock/Rdatasets).
Source files are excluded from this distribution.

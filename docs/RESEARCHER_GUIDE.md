# Try SurveillanceQC in five minutes

[Open the browser checker](https://surveillanceqc.rare-goose-9886.chatgpt.site) · [Share feedback](https://github.com/RajBhatta67/SurveillanceQC/issues/new?template=feedback.yml) · [Report a bug](https://github.com/RajBhatta67/SurveillanceQC/issues/new?template=bug.yml)

Use public aggregate counts or invented examples only. Never share identifiable records.
The feedback forms are public and require GitHub. You can instead reply to the person who invited you.

## Is a blank count the same as a missing year?

1. Run the built-in CDC sample. Verify three annual records and zero findings.
2. Simulate a missing 2023 count. Locate record 3 and explain the warning in your own words.
3. Start over, choose **Paste data**, and try this deliberately altered copy with the middle record removed.

```csv
country,year,cases
United States,2022,121
United States,2024,285
```

Select **Use pasted CSV** and **Run check**. The 2023 gap now appears against the next record, 2024. A blank cell preserves the reporting period. A missing row leaves no record of that period. Neither establishes a reported zero. Would the two results prompt different follow-up questions?

The [original CDC transcription](../examples/cdc_measles/README.md) lists 59 in 2023. Both edits are simulations.

## When is an annual zero worth reviewing?

Use Python 3.11 or later and two original CSVs from the [TidyTuesday archive](https://github.com/rfordatascience/tidytuesday/tree/main/data/2025/2025-06-24). Download cases_month.csv and cases_year.csv together, then run in that folder.

```sh
python -m pip install surveillanceqc==0.1.1rc2
surveillanceqc zeros cases_month.csv cases_year.csv --country iso3 --year-column year --month-column month --count measles_total --count rubella_total --missing-token NA --format html --output annual-review.html
```

Exit 1 is expected. Open the new report and filter for **zero without observations**. Of 1,879 annual zeros in this snapshot, 1,248 had no observed monthly count in the same field. Another 370 had partial coverage and 261 had twelve observed zeros. Check the reporting schedule and definitions before deciding how to handle a flagged record. An independent annual reporting system could validly report a zero.

See the [full method and checksums](REVISIONS.md) and [UK and US cross-checks](VALIDATION.md). Project-run examples establish expected software behavior. They do not establish external adoption.

## What to send back

A useful response can be one sentence. “I expected ___ because ___, but the report said ___, so I would ___.” It is equally helpful to explain why the check would add no value to your current process. Please omit files and personal information.

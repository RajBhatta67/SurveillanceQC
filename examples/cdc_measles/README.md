# CDC annual measles example: provenance

Publisher: U.S. Centers for Disease Control and Prevention (CDC).
Source: [Measles Cases and Outbreaks](https://www.cdc.gov/measles/data-research/index.html),
the yearly case table, years 2022–2024. Accessed December 10, 2026;
page dated December 4, 2026. This example freezes three historical values,
not a live feed. CDC may revise historical data.

| Source year | Source cases |
| --- | --- |
| 2022 | 121 |
| 2023 | 59 |
| 2024 | 285 |

`annual.csv` is a manual transcription of those six numeric cells, not an
original CDC CSV download. The transformation sorts years ascending, names
columns `year` and `cases`, and adds the constant geographic label
`United States`. It does not filter cases, estimate values, or change counts.
The table above is the transcription ledger; no original webpage bytes or
source-download checksum are claimed. `report.json` hashes the local CSV only.

Units: confirmed measles cases reported in the U.S., including international visitors,
not specimens, laboratory tests, or incidence per population. CDC assigns cases
to years using epidemiological weeks of rash onset, which can cross calendar
year boundaries. The schema validates the supplied year label, not onset dates.
There are no disease, age, jurisdiction or vaccination-status strata here.
No missing markers occur in these three records. Revisions should be captured
as a new documented snapshot; the example never auto-updates or deduplicates.
There is no lab-confirmed count column or documented subset denominator here,
so subset checks remain disabled.

Reuse basis: CDC's [Use of Agency Materials](https://www.cdc.gov/other/agencymaterials.html)
permits reuse of most CDC information while identifying exceptions for credited
third-party materials. This example reproduces only the numerical federal
summary, with attribution; no third-party credit was identified for these
selected table values. It includes no logos, images or copied narrative.
CDC data are not relicensed under this repository's MIT software license.
The original information is available at no charge on the linked CDC website.
Use of these materials and links does not imply endorsement of SurveillanceQC
by CDC, ATSDR, HHS, or the United States Government.

See [the executable walkthrough](../../docs/PUBLIC_WALKTHROUGH.md) for commands,
expected results, interpretation, and limitations.

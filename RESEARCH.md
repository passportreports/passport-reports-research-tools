# How to cite passport rankings and visa requirements

## Pick the source that matches the question

For current information, check [visa requirements](https://www.passportreports.com/visa-requirements/) or [passport rankings](https://www.passportreports.com/passport-ranking/) on Passport Reports. You can also use the [MCP tools](#current-lookups-with-mcp). State when you checked and include the effective date if the source gives one. For a policy announced in advance, distinguish the announcement from the date the rule takes effect.

## Citing monthly passport and visitor rankings

Passport Reports reviews **Global Passport and Visitor Rankings (D2)** on the first day of each month and publishes verified changes. Download the [CSV on Kaggle](https://www.kaggle.com/datasets/passportreports/global-passport-and-visitor-rankings) or [Parquet on Hugging Face](https://huggingface.co/datasets/passportreports/passport-rankings). You can also [compare two passports](https://huggingface.co/spaces/passportreports/passport-reports).

Select the reference date from `monthly.releases` in the [edition index](editions.json). The date of a source check may be later than the last published snapshot. Cite the version and the permanent link for the format you used. Publication and reference dates can differ.

> Passport Reports (2027). *Global Passport and Visitor Rankings*. January 1, 2027 snapshot, version 1.0 [Data set]. [Kaggle, version 1](https://www.kaggle.com/datasets/passportreports/global-passport-and-visitor-rankings/versions/1) or [Hugging Face, pinned revision](https://huggingface.co/datasets/passportreports/passport-rankings/tree/bd103aaeec20ec396d5c820ffad8bb45c89298e4).

[January data catalog](https://huggingface.co/spaces/passportreports/passport-reports/resolve/a6fa6b0298bf805421c260b5c737ba31a252a400/catalog.json) · [CSL citation records](https://huggingface.co/spaces/passportreports/passport-reports/resolve/a6fa6b0298bf805421c260b5c737ba31a252a400/citations.json) · [Worked examples](https://huggingface.co/spaces/passportreports/passport-reports/resolve/a6fa6b0298bf805421c260b5c737ba31a252a400/examples.json)

### Why can passports with the same Mobility Score rank differently?

On January 1, 2027, Malaysia, Japan and South Korea each scored 161. Malaysia ranked third with 120 visa-free destinations. Japan and South Korea each had 113 visa-free destinations, 13 electronic travel authorizations and 35 visas on arrival. They shared fourth place.

The global ranking compares the total score first, then visa-free, eTA and visa-on-arrival counts in order. In this snapshot, 21 passports shared six ranks. This left 184 distinct ranks for 199 passports. [Run the calculation on Kaggle](https://www.kaggle.com/code/passportreports/how-passport-rankings-break-mobility-score-ties).

Select `list_id=global` for one row per passport. Use `access_count` on `welcoming` or `restrictive` for inbound visitor access. On those rows, `global_rank` and `mobility_score` still describe the destination’s own passport.

### Comparing a month with a completed year

For an annual comparison, use D4 for completed years. To compare a **2027 snapshot** with year-end 2026, use a dated download. The `year` column alone cannot identify a month or day. Compare the global ranking in D2 with the 2026 observation in D4. A passport can move up or down because other passports changed, even if its own Mobility Score stayed the same.

## Reproducing the 2026 year-end edition

The following sources cover short tourist visits by holders of 199 ordinary passports. Use the [fixed 2026 data index](https://github.com/passportreports/passport-reports-research-tools/blob/627c3e2939a77f0cdd2da8bb58904f5ae759ebc8/datasets.json) for checksums and the [field definitions](https://huggingface.co/spaces/passportreports/passport-reports/resolve/3c11274d2a2f1261fa111fcd32fe123b2ce7f6ea/catalog.json) for data types and keys.

| Question | Source | How to read it |
| --- | --- | --- |
| What rule applied on a route? | [D1 · Visa requirements](https://huggingface.co/datasets/passportreports/visa-requirements-2026/blob/2f9a7110025fc9d4dca21e5c5cfd1b2065d13755/README.md) · [CSV](https://www.kaggle.com/datasets/passportreports/bilateral-visa-requirements-2026/versions/1) | Select the passport held, then the destination. Check the reverse trip separately. |
| How strong was a passport? | [D2 · Passport rankings](https://huggingface.co/datasets/passportreports/passport-rankings-2026/blob/0b22438ca5b84997974cc80ce9745a5770361bb4/README.md) · [CSV](https://www.kaggle.com/datasets/passportreports/global-passport-and-visitor-rankings-2026/versions/1) | Select `list_id=global`. Use `welcoming` to count incoming passports. |
| Was travel visa-free both ways? | [D3 · Visa reciprocity](https://huggingface.co/datasets/passportreports/visa-reciprocity-2026/blob/8b624bfda23ce50f36eecdb957a6879472c59b97/README.md) · [CSV](https://www.kaggle.com/datasets/passportreports/visa-reciprocity-and-one-way-access-2026/versions/1) | Use `visa_free_direction=both`. Pairs appear once, ordered by code. |
| Did a passport gain points when its rank rose? | [D4 · Annual Mobility Scores](https://huggingface.co/datasets/passportreports/passport-history-2020-2026/blob/a9d06092313dabc5061afc02a996329396661698/README.md) · [CSV](https://www.kaggle.com/datasets/passportreports/passport-rankings-and-mobility-scores-2020-2026/versions/1) | Compare both measures for the same code and years. Annual totals cannot identify individual route changes. |

A Mobility Score point covers visa-free entry, electronic travel authorization (eTA) or a visa on arrival. An eVisa alone earns zero. The same category can include entry restrictions. For a planned trip, check effective dates and personal eligibility with the destination’s immigration authority.

## Keep country codes intact

When reading the CSV files with pandas, use `keep_default_na=False`. With default missing-value parsing, Namibia’s code `NA` disappears from 613 cells across the four archived tables. Keep `XK` for Kosovo as text as well. The [validation guide](docs/check-passport-data.md) explains how to run checks without redistributing data.

## How many pairs allowed visa-free travel both ways in 2026?

In the 2026 year-end edition, 3,981 of 19,701 pairs allowed visa-free travel in both directions (`visa_free_direction=both` in D3). Including eTAs and visas on arrival raises the count to 5,761 pairs (`mobility_direction=both`). Neither figure establishes the existence of a treaty.

See the [five worked questions](https://huggingface.co/spaces/passportreports/passport-reports/resolve/3c11274d2a2f1261fa111fcd32fe123b2ce7f6ea/examples.json) for filters, expected results and limits. For a derived figure, report the filter and denominator. Cite the dataset that supplied the observation. Use the software citation for the verification tools. The [four citation records](https://huggingface.co/spaces/passportreports/passport-reports/resolve/3c11274d2a2f1261fa111fcd32fe123b2ce7f6ea/citations.json) identify the datasets separately.

Passport Reports (2026). [Visa Reciprocity and One-Way Access, 2026](https://www.kaggle.com/datasets/passportreports/visa-reciprocity-and-one-way-access-2026/versions/1). Version 1.0 [Data set].

## Current lookups with MCP

Authorized clients can connect to the separate [Passport Reports MCP service](https://mcp.passportreports.com/docs) at `https://mcp.passportreports.com/mcp` over Streamable HTTP. These are read-only requests.

| Request | Tool | Check before reporting |
| --- | --- | --- |
| Entry requirements for a Singapore passport holder visiting Japan | `check_visa_requirement` | Confirm the passport and destination in that order. State the returned version. |
| Compare travel between two countries | `get_visa_reciprocity` with `view=pair` | Read both directions and state which access measure was requested. |
| Look up the global passport ranking | `get_passport_ranking` | Preserve shared ranks. Use `get_passport_summary` for one passport. |
| Compare annual rank and score | `get_passport_history` | Keep missing years blank. Use the archived release to reproduce a published result. |

## Reuse

AI tools are welcome to index our guides, metadata and examples and use individual facts in answers. Cite Passport Reports and link to the dataset. For bulk use, model training or data products, contact us for written permission.

[Data terms](https://www.passportreports.com/passport-reports-data-license/) · [Research inquiries](mailto:research@passportreports.com)

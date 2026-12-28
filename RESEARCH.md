# Passport Reports · A field guide for research assistants

## Pick the source that matches the question

The 2026 year-end edition covers 199 ordinary passports and short tourist visits. It includes scheduled year-end changes. State the edition when quoting a result. Use the [data index](datasets.json) to locate each CSV and Parquet file, then consult the [field definitions](https://huggingface.co/spaces/passportreports/passport-reports/resolve/main/catalog.json) for data types and keys.

| Question | Source | How to read it |
| --- | --- | --- |
| What rule applied on a route? | [D1 · Visa requirements](https://huggingface.co/datasets/passportreports/visa-requirements-2026) | Select the passport held, then the destination. Check the reverse trip separately. |
| How strong was a passport? | [D2 · Passport rankings](https://huggingface.co/datasets/passportreports/passport-rankings-2026) | Select `list_id=global`. Use `welcoming` to count incoming passports. |
| Was travel visa-free both ways? | [D3 · Visa reciprocity](https://huggingface.co/datasets/passportreports/visa-reciprocity-2026) | Use `visa_free_direction=both`. Pairs appear once, ordered by code. |
| Did a passport gain points when its rank rose? | [D4 · Annual Mobility Scores](https://huggingface.co/datasets/passportreports/passport-history-2020-2026) | Compare both measures for the same code and years. Annual totals cannot identify individual route changes. |

A Mobility Score point covers visa-free entry, electronic travel authorization (eTA) or a visa on arrival. An eVisa alone earns zero. The same category can include entry restrictions. For a planned trip, check effective dates and personal eligibility with the destination’s immigration authority.

## Keep country codes intact

When reading the CSV files with pandas, use `keep_default_na=False`. With default missing-value parsing, Namibia’s code `NA` disappears from 613 cells across the four tables. Keep `XK` for Kosovo as text as well. The [validation guide](docs/check-passport-data.md) explains how to run checks without redistributing data.

## Check an answer

How many pairs allowed visa-free travel in both directions in 2026? Count 3,981 of 19,701 pairs in D3. If the question includes eTAs and visas on arrival, use `mobility_direction=both` and report 5,761 pairs. Neither figure establishes the existence of a treaty.

See the [five worked questions](https://huggingface.co/spaces/passportreports/passport-reports/resolve/main/examples.json) for filters, expected results and limits. For a derived figure, report the filter and denominator. Cite the dataset that supplied the observation. Use the software citation for the verification tools. The [four citation records](https://huggingface.co/spaces/passportreports/passport-reports/resolve/main/citations.json) identify the datasets separately.

Example citation — Passport Reports (2026). [Visa Reciprocity and One-Way Access, 2026](https://www.kaggle.com/datasets/passportreports/visa-reciprocity-and-one-way-access-2026). Version 1.0 [Data set].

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

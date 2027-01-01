# Passport Reports Research Tools

[![Research checks](https://github.com/passportreports/passport-reports-research-tools/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/passportreports/passport-reports-research-tools/actions/workflows/checks.yml)

Use these Python tools to verify Passport Reports downloads, recalculate Mobility Scores and compare visa requirements in both directions. The global passport ranking covers 199 ordinary passports, each assessed against 198 destinations for short tourist visits.

[Live passport rankings](https://www.passportreports.com/passport-ranking/) · [Visa requirements](https://www.passportreports.com/visa-requirements/) · [Edition index](https://raw.githubusercontent.com/passportreports/passport-reports-research-tools/main/editions.json) · [How to cite the data](RESEARCH.md)

## Monthly passport and visitor rankings

[Kaggle CSV](https://www.kaggle.com/datasets/passportreports/global-passport-and-visitor-rankings) · [Hugging Face Parquet](https://huggingface.co/datasets/passportreports/passport-rankings) · [Compare two passports](https://huggingface.co/spaces/passportreports/passport-reports) · [Kaggle notebook on ranking ties](https://www.kaggle.com/code/passportreports/how-passport-rankings-break-mobility-score-ties)

**Global Passport and Visitor Rankings (D2)** is our monthly series. We review the data on the first day of each month and publish verified changes. For a current lookup between releases, use [Passport Reports](https://www.passportreports.com/) or the [read-only MCP tools](https://mcp.passportreports.com/docs).

| Question | Select rows by `list_id` | Read these fields |
| --- | --- | --- |
| Where does a passport rank worldwide? | `global` | `global_rank` and `mobility_score` measure outbound access. |
| How many foreign passports have access to a destination? | `welcoming` or `restrictive` | `access_count` measures inbound access. The destination’s own passport keeps its outbound `mobility_score`. |

### January 1, 2027 snapshot · Version 1.0

The two files contain 2,620 rows and 15 fields across 84 overlapping lists. The global list has 199 passports and 184 distinct ranks. Both formats use source version `2027.01.01.163810`.

[Kaggle CSV, version 1](https://www.kaggle.com/datasets/passportreports/global-passport-and-visitor-rankings/versions/1) · [Hugging Face Parquet](https://huggingface.co/datasets/passportreports/passport-rankings/resolve/bd103aaeec20ec396d5c820ffad8bb45c89298e4/passport-rankings-2027-01.parquet) · [Data dictionary](https://huggingface.co/datasets/passportreports/passport-rankings/resolve/bd103aaeec20ec396d5c820ffad8bb45c89298e4/dictionary.csv) · [Cite this snapshot](https://huggingface.co/datasets/passportreports/passport-rankings/tree/bd103aaeec20ec396d5c820ffad8bb45c89298e4)

Check the reference date and SHA-256 checksum in the [edition index](editions.json). The [validation guide](docs/check-passport-data.md) shows how to verify either file. For automated use, see the [JSON-LD data catalog](https://huggingface.co/spaces/passportreports/passport-reports/resolve/main/catalog.json), [CSL citation records](https://huggingface.co/spaces/passportreports/passport-reports/resolve/main/citations.json), [worked examples](https://huggingface.co/spaces/passportreports/passport-reports/resolve/main/examples.json) and [source guide](https://huggingface.co/spaces/passportreports/passport-reports/resolve/main/llms.txt).

## Year-end archive

The annual series (D4) starts in 2020. It adds one observation per passport after each year closes. An in-year ranking belongs to D2. Use the [fixed 2026 index](https://github.com/passportreports/passport-reports-research-tools/blob/627c3e2939a77f0cdd2da8bb58904f5ae759ebc8/datasets.json) to reproduce the **2026 year-end edition** and **2020–2026 annual history**. The 2026 archive includes scheduled changes. Check effective dates before using a historical rule for a trip.

[Field definitions](https://huggingface.co/spaces/passportreports/passport-reports/resolve/3c11274d2a2f1261fa111fcd32fe123b2ce7f6ea/catalog.json) · [Dataset citations](https://huggingface.co/spaces/passportreports/passport-reports/resolve/3c11274d2a2f1261fa111fcd32fe123b2ce7f6ea/citations.json) · [Worked examples](https://huggingface.co/spaces/passportreports/passport-reports/resolve/3c11274d2a2f1261fa111fcd32fe123b2ce7f6ea/examples.json)

- Bilateral Visa Requirements, 2026 · [CSV, version 1](https://www.kaggle.com/datasets/passportreports/bilateral-visa-requirements-2026/versions/1) · [Parquet data card](https://huggingface.co/datasets/passportreports/visa-requirements-2026/blob/2f9a7110025fc9d4dca21e5c5cfd1b2065d13755/README.md)
- Global Passport and Visitor Rankings, 2026 · [CSV, version 1](https://www.kaggle.com/datasets/passportreports/global-passport-and-visitor-rankings-2026/versions/1) · [Parquet data card](https://huggingface.co/datasets/passportreports/passport-rankings-2026/blob/0b22438ca5b84997974cc80ce9745a5770361bb4/README.md)
- Visa Reciprocity and One-Way Access, 2026 · [CSV, version 1](https://www.kaggle.com/datasets/passportreports/visa-reciprocity-and-one-way-access-2026/versions/1) · [Parquet data card](https://huggingface.co/datasets/passportreports/visa-reciprocity-2026/blob/8b624bfda23ce50f36eecdb957a6879472c59b97/README.md)
- Passport Rankings and Mobility Scores, 2020–2026 · [CSV, version 1](https://www.kaggle.com/datasets/passportreports/passport-rankings-and-mobility-scores-2020-2026/versions/1) · [Parquet data card](https://huggingface.co/datasets/passportreports/passport-history-2020-2026/blob/a9d06092313dabc5061afc02a996329396661698/README.md)

In the global ranking, identical access profiles share a rank. Alphabetical order only determines the display order within a tie. [Data usage terms](https://www.passportreports.com/passport-reports-data-license/) apply to the published tables.

## Overview

The tools implement four checks from the [Passport Reports Research Methodology](https://doi.org/10.5281/zenodo.25635682).

1. **Mobility Score** = visa-free destinations + electronic travel authorizations (eTA) + visas on arrival. An eVisa alone earns zero points. A conditional exemption does not by itself qualify a route for a point.
2. **Global ranking ties.** Compare visa-free, eTA and visa-on-arrival counts in that order when scores match. Passports with identical scoring profiles share a rank. Their names appear alphabetically.
3. **Narrow vs. Broad Reciprocity** and one-way visa policy asymmetry across directed origin–destination matrices.
4. **Changes between snapshots**, including rank shifts when a passport’s own score stays the same.

> **Data Scope Notice:** No live production visa records or full 199 × 199 country matrices are stored in this repository. All files in `data/` are synthetic test fixtures (`SYN_A`–`SYN_H`) used strictly for automated verification. For the published tables, follow the Kaggle and Hugging Face links above. See [data terms](DATA_LICENSE.md) for reuse and attribution.

## Repository Structure

```text
passport-reports-research-tools/
├── editions.json                                      # Source checks, monthly releases and year-end archives
├── datasets.json                                      # Original 2026 sources and checksums for D1–D4
├── RESEARCH.md                                        # Source selection, MCP and citation guide
├── check_catalog.py                                   # Data index consistency checks
├── CITATION.cff                                       # Machine-readable academic citation metadata
├── DATA_LICENSE.md                                    # Separation of MIT code license vs. data terms
├── LICENSE                                            # MIT License (code and synthetic fixtures only)
├── README.md                                          # Documentation and usage guide
├── docs/
│   ├── check-passport-data.md                         # Guide to the published tables
│   └── Passport-Reports-Research-Methodology-v1.0.pdf # Archived technical methodology (Zenodo v1.0)
├── data/
│   ├── synthetic_rankings_v1.csv                      # Synthetic ranking fixture (v1)
│   ├── synthetic_rankings_v2.csv                      # Synthetic ranking fixture (v2)
│   ├── synthetic_matrix_v1.csv                        # Synthetic directed bilateral matrix (v1)
│   └── synthetic_matrix_v2.csv                        # Synthetic directed bilateral matrix (v2)
├── src/
│   ├── check_rankings.py                              # Check a monthly D2 file against editions.json
│   ├── check_month.py                                 # Optional offline checks for full research packages
│   ├── check_passport_data.py                         # Cross-check the four published tables
│   ├── compare_passports.py                           # Compare passport rank and Mobility Score
│   ├── scoring.py                                     # Mobility Score & deterministic tie-breaking CLI
│   ├── diff_versions.py                               # Snapshot comparison CLI (rankings & matrices)
│   ├── visa_matrix.py                                 # Shared visa category and route validation
│   └── reciprocity.py                                 # Narrow & broad reciprocity analyzer CLI
└── tests/
    ├── test_rankings.py                               # D2 release and file checks
    ├── test_month.py                                  # Full research package checks
    ├── test_passport_data.py                          # Checks for the published table formats
    └── test_tools.py                                  # Automated verification suite (unittest)
```

## Quick Start

Use **Python 3.10 or later** for the full test suite and the [published data checks](docs/check-passport-data.md). The original synthetic examples below support Python 3.9 or later.

```bash
# 1. Run the automated verification suite
python3 -m unittest discover -s tests -v

# 2. Compute Mobility Scores and deterministic ranks on synthetic data
python3 src/scoring.py data/synthetic_rankings_v1.csv

# 3. Compare two ranking snapshots
python3 src/diff_versions.py --mode rankings data/synthetic_rankings_v1.csv data/synthetic_rankings_v2.csv

# 4. Compare two directed bilateral matrices
python3 src/diff_versions.py --mode matrix data/synthetic_matrix_v1.csv data/synthetic_matrix_v2.csv

# 5. Compute narrow vs. broad reciprocity indicators
python3 src/reciprocity.py data/synthetic_matrix_v1.csv
```

## Interpreting the results

**Visa reciprocity.** Supply one directed route per row with `origin`, `destination` and `category`. Use consistent country codes across both directions and snapshots. API keys such as `visa-free`, `eta`, `visa-on-arrival` and `visa-required` match their display labels. The remaining categories are `e-visa`, `conditional-access` and `entry-not-permitted`. The parser accepts spaces, hyphens and underscores in category names.

Each unordered pair needs two resolved directions. Blank or missing categories, unverified records, routes under review and missing reverse routes are excluded from the denominator. The optional `verification_status` column can flag a provisional category as unverified or under review. The output includes `excluded_pairs` when any observed pairs are excluded. Self-routes are ignored. Unknown categories and conflicting duplicates raise an error.

Narrow reciprocity counts two visa-free directions and is a subset of broad reciprocity. The broad, asymmetric and mutually restricted counts sum to `unordered_pairs`.

**Snapshot comparison.** The ranking comparison reports additions, removals, rank shifts and changes to all seven category counts, even when the Mobility Score stays constant. A positive rank delta means a move toward first place. Deltas are undefined for additions and removals.

Matrix comparisons report changes in normalized categories, review status, `last_updated` and extra rule fields such as `stay_days`. Use matching schemas and reserve extra columns for policy attributes. Verification dates (`last_checked`), publication dates (`publication_date`) and snapshot identifiers (`data_version`) are ignored. A record appearing, disappearing or entering review does not by itself establish a legal change.

## Related Scholarly Records & Official Pages

- [Global Passport Report 2026](https://doi.org/10.5281/zenodo.25716730) (book, PDF and EPUB)
- [Passport Ranking and Visa Requirements, 2026. Research Supplements](https://doi.org/10.6084/m9.figshare.35502739) (tables and code)
- **Research Methodology (v1.0, Zenodo):** [doi.org/10.5281/zenodo.25635682](https://doi.org/10.5281/zenodo.25635682) (Concept DOI: `10.5281/zenodo.25635681`)
- **Q1 2027 Visa Policy Analysis Pre-Registration (OSF Registries):** [doi.org/10.17605/OSF.IO/3FNRP](https://doi.org/10.17605/OSF.IO/3FNRP)
- **Verification & eTA vs. e-Visa Protocol (protocols.io):** [Five-Stage Official Source Verification Protocol](https://www.protocols.io/view/five-stage-official-source-verification-and-eta-vs-ku4acwysf) · [DOI 10.17504/protocols.io.61ge6pymol47/v1](https://doi.org/10.17504/protocols.io.61ge6pymol47/v1)
- **Official Platform & Documentation:**
  - [Passport Reports](https://www.passportreports.com/) · [About](https://www.passportreports.com/about/) · [Methodology](https://www.passportreports.com/passport-reports-methodology/)
  - [Contact](https://www.passportreports.com/contact/) · [Disclaimer](https://www.passportreports.com/passport-reports-disclaimer/) · [Terms of Use](https://www.passportreports.com/passport-reports-terms-of-use/) · [Privacy Policy](https://www.passportreports.com/passport-reports-privacy-policy/)

## Licensing

- **Software Code & Synthetic Fixtures:** Released under the **MIT License** (`LICENSE`).
- **Research Datasets & Editorial Content:** See the [Passport Reports data terms](https://www.passportreports.com/passport-reports-data-license/) and [data license notes](DATA_LICENSE.md).

## Citation

For a monthly observation, cite the dataset, reference date, version and a link to the exact files. See the [January 2027 citation records](https://huggingface.co/spaces/passportreports/passport-reports/resolve/a6fa6b0298bf805421c260b5c737ba31a252a400/citations.json) for an example. For year-end 2026, use the [dataset citations](https://huggingface.co/spaces/passportreports/passport-reports/resolve/3c11274d2a2f1261fa111fcd32fe123b2ce7f6ea/citations.json). The software has a separate citation.

For the file checkers on `main`, cite the exact Git commit you used. The following citation and GitHub’s **Cite this repository** button refer to the released tools.

> Passport Reports, & Kalaycı, M. (2027). *Passport Reports Research Tools: Mobility Scoring, Tie-Breaking, Reciprocity, and Version-Diff Utilities* (Version 1.2.0) [Computer software]. GitHub. https://github.com/passportreports/passport-reports-research-tools/releases/tag/v1.2.0

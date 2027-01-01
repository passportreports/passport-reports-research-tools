# Passport Reports Research Tools

[![Research checks](https://github.com/passportreports/passport-reports-research-tools/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/passportreports/passport-reports-research-tools/actions/workflows/checks.yml)

Check passport rankings, bilateral visa requirements and visa reciprocity for 199 ordinary passports. These Python tools recalculate each Mobility Score from 39,402 international routes and compare CSV and Parquet files locally.

[2026 dataset index](datasets.json) · [Research and citation guide](RESEARCH.md) · [Field definitions](https://huggingface.co/spaces/passportreports/passport-reports/resolve/main/catalog.json) · [Dataset citations](https://huggingface.co/spaces/passportreports/passport-reports/resolve/main/citations.json) · [MCP tools](https://mcp.passportreports.com/docs)

## Which data should I use?

| Research question | Source |
| --- | --- |
| What are the current visa requirements or passport rankings? | Check [Passport Reports](https://www.passportreports.com/) or use the [read-only MCP tools](https://mcp.passportreports.com/docs). Record the date of the lookup. |
| How has a passport changed since year-end 2026? | [Check a 2027 snapshot](docs/check-passport-data.md#check-a-2027-snapshot). Use the same edition of D1–D3 and the archived D4 series. |
| How do I reproduce a published 2026 result? | Use the [2026 data index](datasets.json) for file names, sources and checksums. |

The software supports 2027 snapshots. The downloads below cover the **2026 year-end edition** and **2020–2026 annual history**. When citing a 2027 ranking, include the snapshot date and version. The annual series ends in 2026.

## Archived passport rankings and visa requirements

- Bilateral Visa Requirements, 2026 · [CSV and notebook](https://www.kaggle.com/datasets/passportreports/bilateral-visa-requirements-2026) · [Parquet](https://huggingface.co/datasets/passportreports/visa-requirements-2026)
- Global Passport and Visitor Rankings, 2026 · [CSV and notebook](https://www.kaggle.com/datasets/passportreports/global-passport-and-visitor-rankings-2026) · [Parquet](https://huggingface.co/datasets/passportreports/passport-rankings-2026)
- Visa Reciprocity and One-Way Access, 2026 · [CSV and notebook](https://www.kaggle.com/datasets/passportreports/visa-reciprocity-and-one-way-access-2026) · [Parquet](https://huggingface.co/datasets/passportreports/visa-reciprocity-2026)
- Passport Rankings and Mobility Scores, 2020–2026 · [CSV and notebook](https://www.kaggle.com/datasets/passportreports/passport-rankings-and-mobility-scores-2020-2026) · [Parquet](https://huggingface.co/datasets/passportreports/passport-history-2020-2026)

In the global ranking, identical access profiles share a rank. Alphabetical order only determines the display order within a tie. The [Passport Reports Space](https://huggingface.co/spaces/passportreports/passport-reports) links the four data cards. [Data usage terms](https://www.passportreports.com/passport-reports-data-license/) apply to the published tables.

## Overview

This repository accompanies the **Passport Reports Research Methodology (Version 1.0)** and enables independent researchers, data journalists, and reviewers to verify:

1. **Mobility Score** = visa-free destinations + electronic travel authorizations (eTA) + visas on arrival. An eVisa alone earns zero points. A conditional exemption does not by itself qualify a route for a point.
2. **Ordering in the synthetic examples** (`Mobility Score` → `Visa-Free` → `eTA` → `Visa on Arrival` → alphabetical country name).
3. **Narrow vs. Broad Reciprocity** and one-way visa policy asymmetry across directed origin–destination matrices.
4. **Changes between snapshots**, including rank shifts when a passport’s own score stays the same.

> **Data Scope Notice:** No live production visa records or full 199 × 199 country matrices are stored in this repository. All files in `data/` are synthetic test fixtures (`SYN_A`–`SYN_H`) used strictly for automated verification. For the published tables, follow the Kaggle and Hugging Face links above. See [data terms](DATA_LICENSE.md) for reuse and attribution.

## Repository Structure

```text
passport-reports-research-tools/
├── datasets.json                                      # Sources and checksums for D1–D4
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
│   ├── check_passport_data.py                         # Cross-check the four published tables
│   ├── compare_passports.py                           # Compare passport rank and Mobility Score
│   ├── scoring.py                                     # Mobility Score & deterministic tie-breaking CLI
│   ├── diff_versions.py                               # Snapshot comparison CLI (rankings & matrices)
│   ├── visa_matrix.py                                 # Shared visa category and route validation
│   └── reciprocity.py                                 # Narrow & broad reciprocity analyzer CLI
└── tests/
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

Cite the data behind a finding using the [dataset citations](https://huggingface.co/spaces/passportreports/passport-reports/resolve/main/citations.json). The software has a separate citation.

Use GitHub’s **Cite this repository** button or the following software citation.

> Passport Reports, & Kalaycı, M. (2027). *Passport Reports Research Tools: Mobility Scoring, Tie-Breaking, Reciprocity, and Version-Diff Utilities* (Version 1.2.0) [Computer software]. GitHub. https://github.com/passportreports/passport-reports-research-tools/tree/v1.2.0

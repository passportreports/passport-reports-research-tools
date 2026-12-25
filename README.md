# Passport Reports Research Tools

Open-source Python verification utilities, citation metadata, and methodological documentation maintained by **Passport Reports** for reproducible research on global passport rankings, cross-border mobility, bilateral visa requirements, electronic travel authorizations (eTA), and visa policy reciprocity.

## Overview

This repository accompanies the **Passport Reports Research Methodology (Version 1.0)** and enables independent researchers, data journalists, and reviewers to verify:

1. **Mobility Score computation** (`Mobility Score = Visa-Free + eTA + Visa on Arrival`), confirming that `e-Visa`, `Visa Required`, `Entry Not Permitted`, and `Conditional Access` are excluded from the score.
2. **Deterministic multi-tier tie-breaking** (`Mobility Score` → `Visa-Free` → `eTA` → `Visa on Arrival` → alphabetical country name).
3. **Narrow vs. Broad Reciprocity** and one-way visa policy asymmetry across directed origin–destination matrices.
4. **Snapshot version diffing**, separating substantive policy transitions (`Last Updated`) from unchanged verification checks (`Last Checked`).

> **Data Scope Notice:** No live production visa records or full 199 × 199 country matrices are stored in this repository. All files in `data/` are synthetic test fixtures (`SYN_A`–`SYN_H`) used strictly for automated verification. Official archived research datasets are published separately under persistent DOIs on institutional data repositories (see `DATA_LICENSE.md`).

## Repository Structure

```text
passport-reports-research-tools/
├── CITATION.cff                                       # Machine-readable academic citation metadata
├── DATA_LICENSE.md                                    # Separation of MIT code license vs. data terms
├── LICENSE                                            # MIT License (code and synthetic fixtures only)
├── README.md                                          # Documentation and usage guide
├── docs/
│   └── Passport-Reports-Research-Methodology-v1.0.pdf # Archived technical methodology (Zenodo v1.0)
├── data/
│   ├── synthetic_rankings_v1.csv                      # Synthetic ranking fixture (v1)
│   ├── synthetic_rankings_v2.csv                      # Synthetic ranking fixture (v2)
│   ├── synthetic_matrix_v1.csv                        # Synthetic directed bilateral matrix (v1)
│   └── synthetic_matrix_v2.csv                        # Synthetic directed bilateral matrix (v2)
├── src/
│   ├── scoring.py                                     # Mobility Score & deterministic tie-breaking CLI
│   ├── diff_versions.py                               # Snapshot comparison CLI (rankings & matrices)
│   └── reciprocity.py                                 # Narrow & broad reciprocity analyzer CLI
└── tests/
    └── test_tools.py                                  # Automated verification suite (unittest)
```

## Quick Start

Requires **Python 3.9+** with zero external dependencies (Python standard library only).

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

## Related Scholarly Records & Official Pages

- **Research Methodology (v1.0, Zenodo):** [doi.org/10.5281/zenodo.25635682](https://doi.org/10.5281/zenodo.25635682) (Concept DOI: `10.5281/zenodo.25635681`)
- **Q1 2027 Visa Policy Analysis Pre-Registration (OSF Registries):** [doi.org/10.17605/OSF.IO/3FNRP](https://doi.org/10.17605/OSF.IO/3FNRP)
- **Verification & eTA vs. e-Visa Protocol (protocols.io):** [Five-Stage Official Source Verification Protocol](https://www.protocols.io/view/five-stage-official-source-verification-and-eta-vs-ku4acwysf)
- **Official Platform & Documentation:**
  - [Passport Reports](https://www.passportreports.com/) · [About](https://www.passportreports.com/about/) · [Methodology](https://www.passportreports.com/passport-reports-methodology/)
  - [Contact](https://www.passportreports.com/contact/) · [Disclaimer](https://www.passportreports.com/passport-reports-disclaimer/) · [Terms of Use](https://www.passportreports.com/passport-reports-terms-of-use/) · [Privacy Policy](https://www.passportreports.com/passport-reports-privacy-policy/)

## Licensing

- **Software Code & Synthetic Fixtures:** Released under the **MIT License** (`LICENSE`).
- **Research Datasets & Editorial Content:** Governed separately by official dataset DOIs and Passport Reports terms (`DATA_LICENSE.md`).

## Citation

Use GitHub's **Cite this repository** button (`CITATION.cff`) or cite as:

> Passport Reports. (2026). *Passport Reports Research Tools: Mobility Scoring, Tie-Breaking, Reciprocity, and Version-Diff Utilities* (Version 1.0.0) [Computer software]. GitHub. https://github.com/passportreports/passport-reports-research-tools

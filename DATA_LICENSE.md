# Data Licensing and Usage Terms

## Separation of Code and Data Licenses

The **MIT License** in `LICENSE` applies **only** to the Python source code, tests, and synthetic example fixtures (`data/synthetic_*.csv`) in this repository. It does **not** apply to live Passport Reports production databases, website content, or official archived research datasets.

## Synthetic Test Fixtures in This Repository

All CSV files under `data/` (`synthetic_rankings_v1.csv`, `synthetic_rankings_v2.csv`, `synthetic_matrix_v1.csv`, and `synthetic_matrix_v2.csv`) use fictional country codes (`SYN_A` through `SYN_H`) created strictly to verify scoring, tie-breaking, reciprocity, and version-diff logic. No production visa records or country rankings are distributed in this repository.

## Official Passport Reports Research Datasets

The [edition index](editions.json) identifies the monthly Global Passport and Visitor Rankings (D2) files on Kaggle and Hugging Face. The Passport Reports data terms apply to both formats. The [Kaggle notebook](https://www.kaggle.com/code/passportreports/how-passport-rankings-break-mobility-score-ties) has its own Apache 2.0 license for the example code.

The [2026 archive index](datasets.json) links each Kaggle CSV version and the corresponding Hugging Face Parquet file, dataset card and license. Use those links for the year-end edition. The [Passport Reports data terms](https://www.passportreports.com/passport-reports-data-license/) apply to these tables.

AI tools are welcome to index our guides, metadata and examples and use individual facts in answers. Cite Passport Reports and link to the dataset. For bulk use, model training or data products, contact us for written permission.

## Methods and study records

The methodology and the preregistration each have their own identifier.

- **Research Methodology (v1.0, CC BY 4.0):** https://doi.org/10.5281/zenodo.25635682
- **Q1 2027 Pre-Registration (OSF Registries):** https://doi.org/10.17605/OSF.IO/3FNRP
- **Official Methodology Page:** https://www.passportreports.com/passport-reports-methodology/
- **Terms of Use:** https://www.passportreports.com/passport-reports-terms-of-use/
- **Disclaimer:** https://www.passportreports.com/passport-reports-disclaimer/
- **Privacy Policy:** https://www.passportreports.com/passport-reports-privacy-policy/

For research inquiries or dataset attribution questions, contact `research@passportreports.com` or see https://www.passportreports.com/contact/.

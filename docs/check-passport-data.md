# How to check passport rankings and visa requirements in Python

The command-line tools read files on your computer. They make no network requests and change no data. Keep downloaded data outside the software repository. Existing scoring, reciprocity and version comparison commands continue to use their original inputs.

## Check a monthly ranking file

The monthly series covers **Global Passport and Visitor Rankings (D2)** only. Look up the reference month in `monthly.releases` in the [edition index](../editions.json). Choose one listed format and extract the data file if it came in a ZIP.

Run either example from the current repository with Python 3.10 or later. The sample paths assume that the January files are in a folder named `downloads` next to the repository. For another month, change both the filename and `--month` to match the edition.

```sh
python src/check_rankings.py ../downloads/passport-rankings-2027-01.csv --month 2027-01
python src/check_rankings.py ../downloads/passport-rankings-2027-01.parquet --month 2027-01
```

The command uses the Python standard library to compare the file’s SHA-256 checksum with the published value for that format. A match confirms the file’s identity. Use the [Kaggle notebook](https://www.kaggle.com/code/passportreports/how-passport-rankings-break-mobility-score-ties) to recalculate the global scores and examine ties. See the [citation guide](../RESEARCH.md) for attribution.

## Optional checks for a complete research package

Use this section only if you already have the full research files. These checks require both formats for all four tables. D4 supplies the annual history through the preceding year. A December 1 snapshot cannot establish the year-end figures.

For an edition with a source manifest, use the current repository and Python 3.10 or later. Put `release.json`, `Kaggle/` and `Hugging-Face/` in the same folder. Both data folders must contain D1 through D4, one subfolder per table. Install PyArrow for the format comparison.

```sh
python -m pip install pyarrow
python src/check_month.py ../snapshot --month YYYY-MM
```

Replace `YYYY-MM` with the package’s reference month. Use a manifest from the publisher. Creating one from the files you want to check cannot establish their origin.

| Manifest field | Meaning |
| --- | --- |
| `snapshot_date` | Reference date in YYYY-MM-DD format, always the first of the month |
| `source_version` | Version identifier of the source export |
| `datasets` | An object with D1, D2 and D3, each with `csv_sha256` and `parquet_sha256` for the exact files |

The full-package check matches six files to the manifest, compares rows across formats and verifies the annual baseline.

## How editions are recorded

The website can change between checks. The `source_checks` list records when the pages were checked, their reported version and their modification time. If the data is unchanged, the existing download remains available.

For each published D2 snapshot, record `snapshot_date`, `source_version`, `version` and `files` in one `monthly.releases` entry. The first two fields match a dated source check. Add `csv` or `parquet` to `files` only after verifying the public download. Each format has its own `filename`, `published_on`, versioned `url` and `sha256`. Use a numbered Kaggle version for CSV and a Hugging Face file pinned to the full commit hash for Parquet. Add a second format to the same entry once verified.

Keep the ongoing series and tools in `monthly.links`. For each edition, record the table dimensions and global ranking counts in `statistics`. Pin `space_revision` to the matching Hugging Face Space commit. Use that revision in place of `main` in the catalog, examples and citation links to reproduce the edition. A later data card edit can leave the original Parquet revision unchanged.

When publishing a new snapshot, update the dated example in both guides and the monthly data reference in `CITATION.cff`. Keep earlier editions in the index. Run `python check_catalog.py` to verify the links and dates against the local index.

When the year closes, verify the final D1–D3 tables and match D2 to the new year in D4. Keep the original `datasets.json` for 2026. For each later year, pin `archive/YYYY/datasets.json` to its commit and append a `year_end` entry with the cumulative D4 checksum. Use the same CSV columns, year and code ordering, UTF-8 encoding and LF line endings as the original. The validator checks every earlier year-end checksum before using the new baseline. For example, January 2028 requires verified annual data through 2027.

## Optional four-table comparison for 2027

Use Python 3.10 or later. In a local folder such as `../snapshot/Kaggle`, put one CSV in each of four subfolders.

| Folder | Table | Coverage |
| --- | --- | --- |
| D1 | Bilateral visa requirements | 39,402 directed routes |
| D2 | Passport and visitor rankings | 2,620 entries across 84 lists |
| D3 | Visa reciprocity and one-way access | 19,701 pairs |
| D4 | Annual passport rankings and Mobility Scores | 1,393 observations from 2020 through 2026 |

Use D1–D3 from **one 2027 snapshot** and the [archived D4 table](https://www.kaggle.com/datasets/passportreports/passport-rankings-and-mobility-scores-2020-2026/versions/1). Check the reference date and version in the source record first. The tables record only the year. Use the source release to establish the month and day. Folder names in these commands are examples.

```sh
python src/check_passport_data.py ../snapshot/Kaggle --snapshot-year 2027
python src/compare_passports.py ../snapshot/Kaggle GB TR --snapshot-year 2027
```

Both commands read the year from the rows. Passing `--snapshot-year 2027` also rejects an accidental selection of the 2026 archive. The validator checks D4 against the archived CSV checksum after sorting by year and code and normalizing CSV formatting. Keep [datasets.json](../datasets.json) in the repository root.

For the 2027 comparison, the starting rank and score come from year-end 2026 in D4. The ending values come from the 2027 global list in D2. The tools leave D4 intact. To compare two completed years instead, specify `--start 2025 --end 2026`. The route and reciprocity fields still describe the supplied snapshot.

## Reproduce the 2026 year-end release

Install PyArrow for CSV and Parquet comparisons. From the repository root, pass the public ZIP directly to the validator. It reads both formats without extracting files. You can also pass the folder that contains Kaggle and Hugging-Face after unpacking the ZIP.

```sh
python -m pip install pyarrow
python src/check_passport_data.py ../Passport-Reports-2026-D1-D4-v1.0-Public.zip
```

## Check separate downloads

CSV-only checks need only the Python standard library. The reader skips `dictionary.csv`. To compare formats, put each Parquet file in the matching D1–D4 folder under `Hugging-Face` or in its older `data` subfolder. If both locations contain the same filename, the files must be identical. The validator stops on missing or ambiguous tables, incompatible column types or rows that differ in order or value.

```sh
python -m unittest discover -s tests -p 'test_passport_data.py'
python src/check_passport_data.py ../Kaggle
python src/check_passport_data.py ../Kaggle --parquet-root ../Hugging-Face --snapshot-year 2026
python src/compare_passports.py ../Kaggle GB TR --start 2025 --end 2026
```

## Results

To reproduce the four supplementary tables, follow the README and run `reproduce.py` in the [Figshare research supplements](https://doi.org/10.6084/m9.figshare.35502739). The [Global Passport Report 2026](https://doi.org/10.5281/zenodo.25716730) explains how the rankings and entry categories are defined.

The validator checks both travel directions, category labels and points, inbound and outbound totals, shared ranks, subgroup order, reciprocity and the annual panel. A successful check confirms internal consistency. Verify entry rules with the relevant authority and use the release checksums to identify exact files.

In the validator’s JSON, `rank_changes` counts passports moving up, down or staying in place. `lower_scores` counts passports losing points. The comparison is 2025 to 2026 for the archive, or year-end 2026 to the supplied 2027 snapshot.

In the comparison output, `places_gained` equals starting rank minus ending rank. `score_change` equals ending score minus starting score. For a 2027 snapshot, `routes_2027`, `inbound_access_2027` and `pair_2027` describe the same edition. The archive retains the corresponding `_2026` keys. In each pair, A and B follow ascending code order even if the request reverses the codes.

The Python tests use synthetic examples. The [Passport Reports data terms](https://www.passportreports.com/passport-reports-data-license/) govern research data separately from the code in this repository.

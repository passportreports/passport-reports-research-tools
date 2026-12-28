# Check the four Passport Reports datasets

The two command-line tools read files on your computer. They make no network requests and change no data. Keep downloaded data outside the software repository. Existing scoring, reciprocity and version comparison commands continue to use their original inputs.

## Check the public release

Use Python 3.10 or later. Install PyArrow for CSV and Parquet comparisons. From the repository root, pass the public ZIP directly to the validator. It reads both formats without extracting files. You can also pass the folder that contains Kaggle and Hugging-Face after unpacking the ZIP.

```sh
python -m pip install pyarrow
python src/check_passport_data.py ../Passport-Reports-2026-D1-D4-v1.0-Public.zip
```

## Check separate downloads

Put one CSV in each D1–D4 folder under Kaggle or Harvard-Dataverse. The reader skips dictionary.csv. CSV-only checks need only the Python standard library. For a comparison, keep each Parquet file directly in its D1–D4 folder under Hugging-Face or in the older data subfolder. If both locations contain the same filename, the files must be identical. The validator stops on missing or ambiguous tables.

```sh
python -m unittest discover -s tests -p 'test_passport_data.py'
python src/check_passport_data.py ../Kaggle
python src/check_passport_data.py ../Harvard-Dataverse --parquet-root ../Hugging-Face
python src/compare_passports.py ../Kaggle GB TR --start 2025 --end 2026
```

## Results

To reproduce the four supplementary tables, follow the README and run `reproduce.py` in the [Figshare research supplements](https://doi.org/10.6084/m9.figshare.35502739). The [Global Passport Report 2026](https://doi.org/10.5281/zenodo.25716730) explains how the rankings and entry categories are defined.

The validator prints aggregate counts as JSON. It checks the 2026 coverage and table layouts, two travel directions per pair, category labels and points, inbound and outbound totals, dense ranks, subgroup order, pair direction and the annual panel. An error stops the run. A successful run confirms internal consistency. It cannot verify future entry rules or changes to original source records. Use the release checksums to detect any change to a file.

The comparison command reports start and end ranks and scores for two passports. Places gained equals starting rank minus ending rank. Score change equals ending score minus starting score. The route and visitor fields always refer to year-end 2026. In the pair output, A and B follow ascending code order even if the request reverses the codes.

The Python tests use synthetic examples. The [Passport Reports data terms](https://www.passportreports.com/passport-reports-data-license/) govern research data separately from the code in this repository.

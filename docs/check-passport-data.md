# Check the four Passport Reports datasets

The two command-line tools read files on your computer. They make no network requests and change no data. Keep downloaded data outside the software repository. Existing scoring, reciprocity and version comparison commands continue to use their original inputs.

## Inputs

Use Python 3.10 or later. Put one release CSV in each of four folders named D1, D2, D3 and D4. The table reader ignores dictionary.csv. Both the Kaggle and Harvard Dataverse folder layouts work. Install PyArrow only for the optional Parquet comparison. Each Parquet file belongs under its matching D1–D4 folder in a data subfolder.

Run these commands from the repository root with the prepared dataset folders alongside the repository.

```sh
python -m unittest discover -s tests -p 'test_passport_data.py'
python src/check_passport_data.py ../Kaggle
python src/check_passport_data.py ../Harvard-Dataverse --parquet-root ../Hugging-Face
python src/compare_passports.py ../Kaggle GB TR --start 2025 --end 2026
```

## Results

The validator prints aggregate counts as JSON. It checks the 2026 coverage and table layouts, two travel directions per pair, category labels and points, inbound and outbound totals, dense ranks, subgroup order, pair direction and the annual panel. An error stops the run. A successful run confirms internal consistency. It cannot verify future entry rules or changes to original source records. Use the release checksums to detect any change to a file.

The comparison command reports start and end ranks and scores for two passports. Places gained equals starting rank minus ending rank. Score change equals ending score minus starting score. The route and visitor fields always refer to year-end 2026. In the pair output, A and B follow ascending code order even if the request reverses the codes.

The Python tests use synthetic examples. The [Passport Reports data terms](https://www.passportreports.com/passport-reports-data-license/) govern research data separately from the code in this repository.

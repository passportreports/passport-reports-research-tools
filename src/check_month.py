"""Check a local monthly export against its approved release.json and annual archive."""
import argparse
import csv
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from check_passport_data import (
    YEAR_END, archive_end, one_file, read_tables, require, snapshot_year, verify,
)


def unique_fields(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate field in release.json")
    return result


def check_month(folder, month):
    """Use the source manifest because the data rows carry only a year."""
    require(re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month), "Expected --month YYYY-MM")
    first = date.fromisoformat(month + "-01")
    require(first.year - 1 in YEAR_END, f"Monthly checks require the {first.year - 1} D4 archive")
    manifest = json.loads((folder / "release.json").read_text(encoding="utf-8-sig"),
                          object_pairs_hook=unique_fields)
    require(isinstance(manifest, dict) and manifest.get("snapshot_date") == first.isoformat(),
            f"Expected snapshot_date {first.isoformat()}")
    version = manifest.get("source_version")
    require(isinstance(version, str) and version.strip(), "Missing source_version")
    datasets = manifest.get("datasets")
    require(isinstance(datasets, dict) and set(datasets) == {"D1", "D2", "D3"},
            "Expected exactly D1, D2 and D3 in release.json")
    for key, item in datasets.items():
        require(isinstance(item, dict), f"Missing {key} metadata")
        for field in ("snapshot_date", "source_version"):
            require(item.get(field, manifest[field]) == manifest[field], f"{key} conflicting {field}")
        for subdir, ext in (("Kaggle", "csv"), ("Hugging-Face", "parquet")):
            expected = item.get(ext + "_sha256")
            require(isinstance(expected, str) and re.fullmatch(r"[a-fA-F0-9]{64}", expected),
                    f"{key} invalid {ext}_sha256")
            path = one_file(folder / subdir / key, ext)
            require(hashlib.sha256(path.read_bytes()).hexdigest() == expected.lower(),
                    f"{key} {ext} differs from the {month} manifest")

    tables = read_tables(folder)
    year = snapshot_year(tables, first.year)
    require(archive_end(tables["D4"], year) == year - 1, f"Monthly D4 must end in {year - 1}")
    result = verify(tables, year)
    result.update(snapshot_date=first.isoformat(), source_version=version)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Folder with release.json, Kaggle and Hugging-Face")
    parser.add_argument("--month", required=True, metavar="YYYY-MM")
    args = parser.parse_args()
    try:
        result = check_month(args.folder, args.month)
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

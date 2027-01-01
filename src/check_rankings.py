"""Verify one published D2 ranking file against editions.json without network access."""
import argparse
import hashlib
import json
import re
from datetime import date
from pathlib import Path

INDEX = Path(__file__).resolve().parents[1] / "editions.json"
KAGGLE = "https://www.kaggle.com/datasets/passportreports/global-passport-and-visitor-rankings"
HUGGING_FACE = "https://huggingface.co/datasets/passportreports/passport-rankings"
URLS = {
    "csv": re.escape(KAGGLE) + r"/versions/[1-9][0-9]*",
    "parquet": re.escape(HUGGING_FACE) + r"/resolve/[a-f0-9]{40}/",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def iso_date(value):
    require(isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value), "Expected YYYY-MM-DD")
    return date.fromisoformat(value)


def check_releases(index):
    """Return D2 records keyed by reference month, including only verified formats."""
    monthly = index["monthly"]
    require(monthly["datasets"] == ["D2"], "Monthly downloads cover D2 only")
    require(isinstance(monthly["releases"], list), "Expected a list of D2 releases")
    sources = {(entry["checked_on"], entry["source_version"]) for entry in index["source_checks"]}
    years = {entry["year"] for entry in index["year_end"]}
    records = {}
    seen_urls = set()
    previous = None
    for entry in monthly["releases"]:
        day = iso_date(entry["snapshot_date"])
        require(day.day == 1 and day.year - 1 in years, "Expected a first-of-month date after a closed year")
        require(previous is None or day > previous, "D2 dates must be unique and increasing")
        require((day.isoformat(), entry["source_version"]) in sources, "No matching source check")
        require(re.fullmatch(r"[0-9]+\.[0-9]+", entry["version"]), "Expected a D2 version such as 1.0")
        files = entry["files"]
        require(isinstance(files, dict) and files and files.keys() <= URLS.keys(), "Expected CSV or Parquet")
        for fmt, file in files.items():
            name = f"passport-rankings-{day:%Y-%m}.{fmt}"
            require(file["filename"] == name, "Wrong D2 filename")
            require(iso_date(file["published_on"]) >= day, "Publication precedes snapshot")
            pattern = URLS[fmt] + (re.escape(name) if fmt == "parquet" else "")
            require(re.fullmatch(pattern, file["url"]), f"Expected a versioned {fmt} URL")
            require(file["url"] not in seen_urls, "A D2 file URL cannot identify two months")
            seen_urls.add(file["url"])
            require(re.fullmatch("[a-f0-9]{64}", file["sha256"]), f"Invalid {fmt} SHA-256")
        records[day.strftime("%Y-%m")] = entry
        previous = day
    return records


def verify_file(path, month, index):
    require(re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month), "Expected --month YYYY-MM")
    records = check_releases(index)
    require(month in records, f"No D2 download listed for {month}")
    record = records[month]
    fmt = path.suffix.lstrip(".").lower()
    require(fmt in record["files"], f"No matching D2 format listed for {month}")
    file = record["files"][fmt]
    require(hashlib.sha256(path.read_bytes()).hexdigest() == file["sha256"], "D2 checksum mismatch")
    return {"dataset": "D2", "snapshot_date": record["snapshot_date"], "version": record["version"],
            "source_version": record["source_version"], "format": fmt, "sha256": file["sha256"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--month", required=True, metavar="YYYY-MM")
    args = parser.parse_args()
    try:
        result = verify_file(args.file, args.month, json.loads(INDEX.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))

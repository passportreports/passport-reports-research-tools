"""Check public metadata and the CSV reader using only synthetic data."""
import calendar
import csv
import json
import re
from datetime import date, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from src.check_passport_data import HEADERS, read_tables
from src.check_rankings import HUGGING_FACE, KAGGLE, check_releases

ROOT = Path(__file__).resolve().parent
REPO = "https://github.com/passportreports/passport-reports-research-tools"
SPACE = "https://huggingface.co/spaces/passportreports/passport-reports/resolve"
REVISION = r"[0-9a-f]{40}"
RAW = "https://raw.githubusercontent.com/passportreports/passport-reports-research-tools"
LINK = re.compile(r"\]\((https://[^)]+)\)")


def check(condition, label):
    if not condition:
        raise ValueError(label)


def check_links(catalog, docs, guide, citation):
    version = re.search(r'^version: "([^"]+)"$', citation, re.MULTILINE)
    check(version and f"Version {version[1]}" in docs, "Software version")
    release = f"{REPO}/releases/tag/v{version[1]}"
    check(f'url: "{release}"' in citation.splitlines()
          and re.search(re.escape(release) + r"(?=\s|\)|$)", docs), "Software citation")
    check(f"{REPO}/tree/" not in docs + guide + citation, "Use the release page for citations")

    # Both guides must point to the same archived edition.
    links = set(LINK.findall(docs)) & set(LINK.findall(guide))
    schema = re.fullmatch(rf"{re.escape(SPACE)}/({REVISION})/catalog\.json", catalog["schema"])
    check(schema, "Space revision")
    for field, name in (("schema", "catalog"), ("citations", "citations"), ("examples", "examples")):
        url = f"{SPACE}/{schema[1]}/{name}.json"
        check(catalog[field] == url and url in links, name + " archive link")

    for item in catalog["datasets"]:
        key, table, parquet = item["id"], item["csv"], item["parquet"]
        csv_url = table["landing_page"] + "/versions/1"
        check(table["version_url"] == csv_url and csv_url in links, key + " CSV version")
        check(item["title"] in citation and f'url: "{csv_url}"' in citation, key + " citation")
        base = parquet["landing_page"]
        card = re.fullmatch(rf"{re.escape(base)}/blob/({REVISION})/README\.md", parquet["card_url"])
        check(card and parquet["card_url"] in links, key + " dataset card")
        check(parquet["license_url"] == f"{base}/resolve/{card[1]}/LICENSE", key + " license")
        # The original file may predate its card and license.
        pattern = rf"{re.escape(base)}/resolve/{REVISION}/{re.escape(parquet['filename'])}"
        check(re.fullmatch(pattern, parquet["pinned_url"]), key + " Parquet revision")


def check_monthly(monthly, docs, guide, citation):
    """Check discovery links separately from the last published snapshot."""
    links = monthly["links"]
    doc_urls, guide_urls = set(LINK.findall(docs)), set(LINK.findall(guide))
    common = doc_urls & guide_urls
    expected = {"kaggle": KAGGLE, "hugging_face": HUGGING_FACE, "compare": SPACE.removesuffix("/resolve"),
                "notebook": "https://www.kaggle.com/code/passportreports/how-passport-rankings-break-mobility-score-ties"}
    for key, url in expected.items():
        check(links[key] == url and url in common, "Monthly " + key)

    latest = monthly["releases"][-1]
    day = date.fromisoformat(latest["snapshot_date"])
    label = f"{calendar.month_name[day.month]} {day.day}, {day.year}"
    check(label in docs and label in guide and latest["source_version"] in docs, "Latest D2 snapshot")
    check(all(monthly["title"] in text and f'version {latest["version"]}' in text.lower()
              for text in (docs, guide)), "D2 title or version")
    stats = latest["statistics"]
    for key, noun in (("rows", "rows"), ("fields", "fields"), ("lists", "overlapping lists"),
                      ("passports", "passports"), ("global_ranks", "distinct ranks")):
        check(f'{stats[key]:,} {noun}' in docs, "D2 " + key)

    revision = latest["space_revision"]
    check(re.fullmatch(REVISION, revision), "Monthly Space revision")
    for key in ("catalog", "examples", "citations", "llms"):
        filename = "llms.txt" if key == "llms" else f"{key}.json"
        live = f"{SPACE}/main/{filename}"
        check(links[key] == live and live in doc_urls, "Current " + filename)
        if key != "llms":
            check(f"{SPACE}/{revision}/{filename}" in guide_urls, "Dated " + filename)

    files = latest["files"]
    for fmt, file in files.items():
        check(file["url"] in doc_urls, "Monthly " + fmt)
        if fmt == "csv":
            check(file["url"] in common, "Kaggle citation")
        else:
            tree = file["url"].rsplit("/", 1)[0].replace("/resolve/", "/tree/")
            check(tree in common, "Hugging Face citation")
    reference = files.get("csv") or files["parquet"]
    fields = [f'title: "{monthly["title"]}"', f'date-published: "{reference["published_on"]}"',
              f'version: "{latest["version"]}"', f'url: "{reference["url"]}"']
    check(any(all(field in block for field in fields) for block in citation.split("  - type: data\n")[1:]),
          "D2 citation metadata")


def check_editions(editions, docs, guide, archive, citation):
    """Keep website checks, monthly downloads and completed years distinct."""
    for name in ("rankings", "visa_requirements"):
        url = editions["live"][name]
        check(url in docs and url in guide, name + " live source")
    check(f"{RAW}/main/editions.json" in docs and "](editions.json)" in guide, "Edition index")
    checks = editions["source_checks"]
    days = [date.fromisoformat(item["checked_on"]) for item in checks]
    check(days and days == sorted(set(days)), "Unique, ordered source checks")
    for day, item in zip(days, checks):
        modified = datetime.fromisoformat(item["source_modified_at"].replace("Z", "+00:00"))
        check(modified.tzinfo and modified.date() <= day and item["source_version"].strip(), "Source date or version")

    annual = editions["year_end"]
    years = [item["year"] for item in annual]
    check(years == list(range(2026, 2026 + len(years))) and years, "Year-end sequence")
    for item in annual:
        check(item["annual_rankings"] == f'2020/{item["year"]}', "Annual coverage")
        check(re.fullmatch("[0-9a-f]{64}", item["d4_csv_sha256"]), "D4 checksum")
        path = "datasets.json" if item["year"] == 2026 else f'archive/{item["year"]}/datasets.json'
        check(re.fullmatch(rf"{re.escape(RAW)}/{REVISION}/{re.escape(path)}", item["index"]), "Fixed archive index")
    check(annual[0]["d4_csv_sha256"] == archive["datasets"][-1]["csv"]["sha256"], "Original D4")
    first_index = annual[0]["index"].replace(RAW + "/", REPO + "/blob/")
    check(first_index in docs and first_index in guide, "Original archive citation")

    if check_releases(editions):
        check_monthly(editions["monthly"], docs, guide, citation)


def main():
    catalog = json.loads((ROOT / "datasets.json").read_text(encoding="utf-8"))
    docs = (ROOT / "README.md").read_text(encoding="utf-8")
    guide = (ROOT / "RESEARCH.md").read_text(encoding="utf-8")
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    check(catalog["status"] == "archived" and catalog["edition"] == "2026 year-end", "Archive edition")
    check(catalog["current_lookups"] in docs, "Current source")
    check("  - type: dataset" not in citation, "Use the CFF reference type data")
    check_links(catalog, docs, guide, citation)
    editions = json.loads((ROOT / "editions.json").read_text(encoding="utf-8"))
    check_editions(editions, docs, guide, catalog, citation)
    entries = catalog["datasets"]
    check([item["id"] for item in entries] == list(HEADERS), "Expected D1 through D4 in order")
    with TemporaryDirectory() as temporary:
        base = Path(temporary)
        for item, expected in zip(entries, [199 * 198, 2620, 199 * 198 // 2, 199 * 7]):
            key = item["id"]
            fields = HEADERS[key].split()
            period = "2020/2026" if key == "D4" else "2026"
            check(item["coverage"] == catalog["temporal_coverage"][key] == period, key + " coverage")
            check(item["rows"] == expected and item["fields"] == fields, key + " dimensions")
            check(item["version"] == "1.0" and set(item["primary_key"]) <= set(fields), key + " version or key")
            for fmt in ("csv", "parquet"):
                file = item[fmt]
                check(file["landing_page"] in docs and file["filename"].endswith("." + fmt), key + " source")
                check(re.fullmatch("[a-f0-9]{64}", file["sha256"]), key + " checksum format")
            folder = base / key
            folder.mkdir()
            with (folder / item["csv"]["filename"]).open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(fields)
                writer.writerow(["NA" if "code" in field else "1" for field in fields])
        for key, rows in read_tables(base).items():
            codes = [v for col, v in rows[0].items() if "code" in col]
            check(codes and all(code == "NA" for code in codes), key + " country code")
    print("Software citation, monthly D2 links, archive metadata and literal NA codes passed.")


if __name__ == "__main__":
    main()

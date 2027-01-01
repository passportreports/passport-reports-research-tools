"""Offline checks for Passport Reports D1–D4. Python 3.10 or later."""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import itertools
import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

CATEGORIES = ("visa_free", "eta", "visa_on_arrival", "visa_required")
HEADERS = {
    "D1": "year passport_code passport destination_code destination score_group source_label mobility_point",
    "D2": "year scope list_id list_name code country list_rank global_rank mobility_score count_direction visa_free eta visa_on_arrival visa_required access_count",
    "D3": "year code_a country_a code_b country_b visa_free_direction mobility_direction",
    "D4": "year code country global_rank mobility_score",
}
NUMBERS = {"year", "mobility_point", "list_rank", "global_rank", "mobility_score", "access_count", *CATEGORIES}
LABELS = {
    "visa_required": {"Entry not permitted", "Entry restriction", "eVisa", "eVisitor", "eVisa (fast track)"},
    "visa_on_arrival": {"eVisa Also Available", "EASE", "Exit-Entry Permit", "eVisa on Arrival"},
    "visa_free": {"Arrival Card", "Tourist Card", "Digital Arrival Card", "E-Ticket", "EASE"},
    "eta": {"Tourist Registration", "Pre-Enrollment", "Visa waiver registration", "eVisitor visa (Subclass 651)"},
}
SCOPES = {"global":1, "region":10, "institution":22, "visitor":2, "language":24,
          "government":12, "currency":7, "population":1, "destination_access":5}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def year_end_hashes(root):
    """Keep the original D4 checksum and accept only consecutive year-end additions."""
    catalog = json.loads((root / "datasets.json").read_text(encoding="utf-8"))
    original = next(item["csv"]["sha256"] for item in catalog["datasets"] if item["id"] == "D4")
    path = root / "editions.json"
    if not path.exists():
        return {2026: original}
    entries = json.loads(path.read_text(encoding="utf-8")).get("year_end")
    require(isinstance(entries, list) and entries, "Missing year_end in editions.json")
    hashes = {}
    for year, entry in enumerate(entries, 2026):
        require(isinstance(entry, dict) and entry.get("year") == year, f"Expected year_end {year}")
        digest = entry.get("d4_csv_sha256")
        require(isinstance(digest, str) and re.fullmatch("[0-9a-f]{64}", digest),
                f"Invalid D4 checksum for {year}")
        hashes[year] = digest
    require(hashes[2026] == original, "The original D4 checksum must match datasets.json")
    return hashes


YEAR_END = year_end_hashes(Path(__file__).resolve().parents[1])
LAST_ANNUAL = max(YEAR_END)
ANNUAL_YEARS = range(2020, LAST_ANNUAL + 1)
SNAPSHOT_YEARS = (*YEAR_END, LAST_ANNUAL + 1)


def one_file(folder, ext):
    """Look only in the published folder and the legacy Parquet subfolder."""
    locations = [folder]
    if ext == "parquet":
        locations.append(folder / "data")
    matches = []
    for location in locations:
        if location.is_dir():
            matches.append([p for p in location.iterdir()
                            if p.is_file() and p.name.endswith("." + ext)
                            and p.name != "dictionary.csv"])
        else:
            matches.append([])
    paths = list(itertools.chain.from_iterable(matches))
    # Earlier instructions asked readers to copy the file into data/.
    if len(matches) == 2 and all(len(group) == 1 for group in matches):
        if paths[0].name == paths[1].name and paths[0].read_bytes() == paths[1].read_bytes():
            return paths[0]
    require(len(paths) == 1, f"Expected one {ext} table in {folder}, found {len(paths)}")
    return paths[0]


def read_tables(base: Path, parquet: Path | None = None):
    """Read the public ZIP in place, its extracted root, or separate folders."""
    if base.is_file() and base.suffix.lower() == ".zip":
        require(parquet is None, "The public ZIP already includes the Parquet folder")
        with zipfile.ZipFile(base) as archive:
            root = zipfile.Path(archive)
            return _read_tables(root / "Kaggle", root / "Hugging-Face")
    if (base / "Kaggle").is_dir() and (base / "Hugging-Face").is_dir():
        return _read_tables(base / "Kaggle", parquet or base / "Hugging-Face")
    return _read_tables(base, parquet)


def _read_tables(base, parquet):
    if parquet is not None:
        try:
            import pyarrow as pa
            import pyarrow.parquet as pq
        except ImportError as exc:
            raise ValueError("Install PyArrow to compare Parquet files") from exc
    tables = {}
    for dataset, header in HEADERS.items():
        file = one_file(base / dataset, "csv")
        with file.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            require(reader.fieldnames == header.split(), f"{dataset} columns or column order")
            entries = []
            for row in reader:
                where = f"{dataset} line {reader.line_num}"
                require(None not in row and all(v and v.strip() == v for v in row.values()), where + " missing or malformed value")
                for key in NUMBERS.intersection(row):
                    require(re.fullmatch(r"0|[1-9][0-9]*", row[key]), where + " invalid integer in " + key)
                    row[key] = int(row[key])
                entries.append(row)
            tables[dataset] = entries
        if parquet is not None:
            counterpart = one_file(parquet / dataset, "parquet")
            with counterpart.open("rb") as source:
                tab = pq.read_table(source)
            require(tab.column_names == header.split(), dataset + " Parquet schema mismatch")
            for field in tab.schema:
                valid = (pa.types.is_integer(field.type) if field.name in NUMBERS
                         else pa.types.is_string(field.type) or pa.types.is_large_string(field.type))
                require(valid, f"{dataset} Parquet type mismatch in {field.name}")
            require(tab.to_pylist() == entries, dataset + " CSV and Parquet differ")
    return tables


def dense(profiles, descending=True):
    ordered = sorted(set(profiles.values()), reverse=descending)
    ranks = {key: i for i, key in enumerate(ordered, 1)}
    return {c: ranks[key] for c, key in profiles.items()}


def direction(forward, reverse):
    if forward and reverse:
        return "both"
    if forward:
        return "a_to_b"
    return "b_to_a" if reverse else "neither"


def profile(counts):
    f, e, a = (counts[k] for k in CATEGORIES[:3])
    return (f + e + a, f, e, a)


def route_year(entries):
    years = {row["year"] for row in entries}
    require(len(years) == 1, "D1 expected a single snapshot year")
    year = years.pop()
    require(year in SNAPSHOT_YEARS, f"D1 unsupported snapshot year {year}")
    return year


def snapshot_year(tables, expected=None):
    """Require one year across D1–D3. The files do not encode the month."""
    year = route_year(tables["D1"])
    require(expected is None or year == expected, f"D1 expected {expected}, found {year}")
    for key in ("D2", "D3"):
        require({row["year"] for row in tables[key]} == {year}, f"{key} expected only {year} rows")
    return year


def archive_end(rows, year):
    """An annual edition includes its own year. A snapshot uses the preceding year-end."""
    last = max((row["year"] for row in rows), default=None)
    require(last in YEAR_END and last in (year - 1, year), f"D4 expected a verified year-end for {year}")
    return last


def check_archive(rows):
    """Compare each cumulative D4 release after normalizing order and line endings."""
    ordered = sorted(rows, key=lambda row: (row["year"], row["code"]))
    require(ordered and ordered[-1]["year"] in YEAR_END, "D4 missing a verified year-end")
    for year, expected in YEAR_END.items():
        if year > ordered[-1]["year"]:
            break
        stream = io.StringIO()
        writer = csv.DictWriter(stream, fieldnames=HEADERS["D4"].split(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(row for row in ordered if row["year"] <= year)
        digest = hashlib.sha256(stream.getvalue().encode("utf-8")).hexdigest()
        require(digest == expected, f"D4 differs from the 2020–{year} archive")


def routes_check(entries, year=None):
    if year is None:
        year = route_year(entries)
    labels, routes = {}, {}
    outbound, inbound = defaultdict(Counter), defaultdict(Counter)
    for row in entries:
        a, b = row["passport_code"], row["destination_code"]
        key = a, b
        require(a != b and key not in routes, f"D1 domestic or duplicate route {key}")
        for code, name in [(a, row["passport"]), (b, row["destination"])]:
            require(re.fullmatch("[A-Z]{2}", code) and labels.setdefault(code, name) == name, f"D1 code or name {code}")
        cat = row["score_group"]
        require(row["year"] == year and cat in CATEGORIES, f"D1 year or group {key}")
        require(row["source_label"] in LABELS[cat] | {"No additional label"}, f"D1 label {key}")
        require(row["mobility_point"] == int(cat != "visa_required"), f"D1 point {key}")
        routes[key] = cat
        outbound[a][cat] += 1
        inbound[b][cat] += 1
    require(len(labels) >= 2 and len(routes) == len(labels) * (len(labels)-1), "D1 missing route")
    return labels, routes, outbound, inbound


def reciprocity_check(entries, routes):
    pairs = set()
    totals = defaultdict(Counter)
    for row in entries:
        a, b = row["code_a"], row["code_b"]
        require(a < b and (a,b) not in pairs, f"D3 pair order or duplicate {a} {b}")
        require((a,b) in routes and (b,a) in routes, "D3 unknown pair")
        pairs.add((a,b))
        ab, ba = routes[a,b], routes[b,a]
        for field, allowed in [("visa_free_direction", CATEGORIES[:1]), ("mobility_direction", CATEGORIES[:3])]:
            result = direction(ab in allowed, ba in allowed)
            require(row[field] == result, f"D3 direction mismatch {a} {b} {field}")
            totals[field][result] += 1
    require(2*len(pairs) == len(routes), "D3 missing pair")
    return dict(totals)


def yearly_changes(history, earlier, later):
    old = {c for y,c in history if y == earlier}
    new = {c for y,c in history if y == later}
    require(old == new and old, "D4 unmatched passports")
    changes = {}
    for c in sorted(old):
        old_rank, old_score = history[earlier,c]
        new_rank, new_score = history[later,c]
        changes[c] = (old_rank-new_rank, new_score-old_score)
    return changes


def verify(tables, expected_year=None):
    year = snapshot_year(tables, expected_year)
    last = archive_end(tables["D4"], year)
    annual_years = range(ANNUAL_YEARS[0], last + 1)
    labels, routes, outbound, inbound = routes_check(tables["D1"], year)
    require(len(labels) == 199, "D1 expected 199 passports")
    passports = {c:profile(outbound[c]) for c in labels}
    visitors = {c:profile(inbound[c]) for c in labels}
    global_rank = dense(passports)
    expected = {"global":global_rank, "welcoming":dense(visitors), "restrictive":dense(visitors,False)}
    lists, info = defaultdict(dict), {}
    for row in tables["D2"]:
        c, key = row["code"], row["list_id"]
        tag = row["scope"], row["list_name"]
        pos = row["list_rank"]
        require(labels.get(c) == row["country"], f"D2 identity {key} {c}")
        require(info.setdefault(key,tag) == tag and c not in lists[key], f"D2 list or duplicate {key} {c}")
        lists[key][c] = pos
        incoming = key in ("welcoming","restrictive")
        require((tag[0] == "visitor") == incoming and (tag[0] == "global") == (key == "global"), f"D2 scope {key}")
        require(row["count_direction"] == ("inbound" if incoming else "outbound"), f"D2 direction {key} {c}")
        counts = (inbound if incoming else outbound)[c]
        require(all(row[k] == counts[k] for k in CATEGORIES), f"D2 counts {key} {c}")
        require(row["access_count"] == profile(counts)[0], f"D2 access {key} {c}")
        require((row["global_rank"],row["mobility_score"]) == (global_rank[c],passports[c][0]), f"D2 passport {key} {c}")
    for key, ranks in expected.items():
        require(lists[key] == ranks, f"D2 ranking mismatch in {key}")
    for key, group in lists.items():
        if key in expected:
            continue
        require(sorted(group.values()) == list(range(1,len(group)+1)), f"D2 list positions {key}")
        if info[key][0] != "population":
            order = [global_rank[c] for c in sorted(group, key=group.get)]
            require(order == sorted(order), f"D2 order {key}")
        else:
            require(set(group) == set(labels), "D2 population coverage")
    require(len(tables["D2"]) == 2620 and Counter(x[0] for x in info.values()) == SCOPES, "D2 coverage")
    pairs = reciprocity_check(tables["D3"], routes)
    for row in tables["D3"]:
        require(all(labels[row["code_"+k]] == row["country_"+k] for k in "ab"), "D3 identity")
    history = {}
    for row in tables["D4"]:
        y,c = row["year"],row["code"]
        rank,score = row["global_rank"],row["mobility_score"]
        require((y,c) not in history and labels.get(c) == row["country"], f"D4 identity {y} {c}")
        require(1 <= rank <= len(labels) and 0 <= score < len(labels), f"D4 value {y} {c}")
        history[y,c] = rank,score
        if y == year == last:
            require((rank,score) == (global_rank[c],passports[c][0]), f"D4 current rank or score {c}")
    require(set(history) == set(itertools.product(annual_years, labels)), f"D4 expected the complete 2020–{last} panel")
    for y in annual_years:
        rankscore = {}
        for c in labels:
            rank,score = history[y,c]
            require(rankscore.setdefault(rank,score) == score, f"D4 shared score mismatch in {y}")
        require(sorted(rankscore) == list(range(1,len(rankscore)+1)), f"D4 gap in ranks {y}")
        require([rankscore[k] for k in sorted(rankscore)] == sorted(rankscore.values(), reverse=True), f"D4 rank order {y}")
    check_archive(tables["D4"])
    if year > last:
        # Compare the snapshot with the last annual observation without extending D4.
        history.update({(year, c): (global_rank[c], passports[c][0]) for c in labels})
    change = yearly_changes(history, year - 1, year)
    result = {"observations":{k:len(v) for k,v in tables.items()}, "lists":len(lists),
            "outbound_routes":dict(Counter(routes.values())), "reciprocity":pairs,
            "rank_changes":dict(Counter("up" if x>0 else "down" if x<0 else "same" for x,_ in change.values())),
            "lower_scores":sum(y<0 for _,y in change.values())}
    if year > last:
        result.update(snapshot_year=year, baseline_year=last)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_root", type=Path, help="Public ZIP, extracted release, or D1–D4 CSV folder")
    parser.add_argument("--parquet-root", type=Path, help="D1–D4 Parquet folder for separate downloads")
    parser.add_argument("--snapshot-year", type=int, choices=SNAPSHOT_YEARS, help="Require this year in D1–D3")
    args = parser.parse_args()
    try:
        result = verify(read_tables(args.csv_root, args.parquet_root), args.snapshot_year)
    except (ValueError, OSError, csv.Error, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

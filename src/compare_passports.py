"""Compare two passports and their bilateral access using a local validated release."""
import argparse
import csv
import json
import zipfile
from pathlib import Path
from check_passport_data import (ANNUAL_YEARS, SNAPSHOT_YEARS, archive_end,
                                 read_tables, snapshot_year, verify, yearly_changes)


def compare(tables, a, b, start=None, end=None):
    year = snapshot_year(tables)
    last = archive_end(tables["D4"], year)
    end = year if end is None else end
    start = end - 1 if start is None else start
    if a == b or not ANNUAL_YEARS[0] <= start < end <= year:
        raise ValueError(f"Select distinct codes and increasing years within {ANNUAL_YEARS[0]}–{year}")
    world = {r["code"]: r for r in tables["D2"] if r["list_id"] == "global"}
    if {a,b} - world.keys():
        raise ValueError("Unknown passport code")
    history = {(r["year"],r["code"]):(r["global_rank"],r["mobility_score"]) for r in tables["D4"]}
    if year > last:
        history.update({(year, c): (row["global_rank"], row["mobility_score"]) for c, row in world.items()})
    changes = yearly_changes(history,start,end)
    welcome = {r["code"]: r for r in tables["D2"] if r["list_id"] == "welcoming"}
    result = {"start_year":start, "end_year":end, "passports":{}, f"routes_{year}":{}}
    if year > last:
        result.update(snapshot_year=year, end_source="D2" if end == year else "D4")
    for code in (a,b):
        result["passports"][code] = {
            "country":world[code]["country"],
            "start_rank":history[start,code][0], "end_rank":history[end,code][0],
            "start_score":history[start,code][1], "end_score":history[end,code][1],
            "places_gained":changes[code][0], "score_change":changes[code][1],
            f"inbound_access_{year}":welcome[code]["access_count"],
        }
    for row in tables["D1"]:
        c,d = row["passport_code"],row["destination_code"]
        if {c,d} == {a,b}:
            result[f"routes_{year}"][f"{c}_to_{d}"] = {k:row[k] for k in ("score_group","source_label","mobility_point")}
    pair = next(r for r in tables["D3"] if {r["code_a"],r["code_b"]} == {a,b})
    result[f"pair_{year}"] = {k:pair[k] for k in ("code_a","code_b","visa_free_direction","mobility_direction")}
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv_root",type=Path)
    p.add_argument("a",type=str.upper)
    p.add_argument("b",type=str.upper)
    p.add_argument("--start", type=int, help="Starting year (default: year before --end)")
    p.add_argument("--end", type=int, help="Ending year (default: D1–D3 snapshot year)")
    p.add_argument("--snapshot-year", type=int, choices=SNAPSHOT_YEARS, help="Require this year in D1–D3")
    args = p.parse_args()
    try:
        data = read_tables(args.csv_root)
        verify(data, args.snapshot_year)
        result = compare(data, args.a, args.b, args.start, args.end)
    except (ValueError, OSError, csv.Error, zipfile.BadZipFile) as exc:
        p.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))

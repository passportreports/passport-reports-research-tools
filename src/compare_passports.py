"""Compare two passports and their bilateral access using a local validated release."""
import argparse
import json
from pathlib import Path
from check_passport_data import read_tables, verify, yearly_changes


def compare(tables, a, b, start, end):
    if a == b or not 2020 <= start < end <= 2026:
        raise ValueError("Select distinct codes and increasing years within 2020–2026")
    world = {r["code"]: r for r in tables["D2"] if r["list_id"] == "global"}
    if {a,b} - world.keys():
        raise ValueError("Unknown passport code")
    history = {(r["year"],r["code"]):(r["global_rank"],r["mobility_score"]) for r in tables["D4"]}
    changes = yearly_changes(history,start,end)
    welcome = {r["code"]: r for r in tables["D2"] if r["list_id"] == "welcoming"}
    result = {"start_year":start, "end_year":end, "passports":{}, "routes_2026":{}}
    for code in (a,b):
        result["passports"][code] = {
            "country":world[code]["country"],
            "start_rank":history[start,code][0], "end_rank":history[end,code][0],
            "start_score":history[start,code][1], "end_score":history[end,code][1],
            "places_gained":changes[code][0], "score_change":changes[code][1],
            "inbound_access_2026":welcome[code]["access_count"],
        }
    for row in tables["D1"]:
        c,d = row["passport_code"],row["destination_code"]
        if {c,d} == {a,b}:
            result["routes_2026"][f"{c}_to_{d}"] = {k:row[k] for k in ("score_group","source_label","mobility_point")}
    pair = next(r for r in tables["D3"] if {r["code_a"],r["code_b"]} == {a,b})
    result["pair_2026"] = {k:pair[k] for k in ("code_a","code_b","visa_free_direction","mobility_direction")}
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv_root",type=Path)
    p.add_argument("a",type=str.upper)
    p.add_argument("b",type=str.upper)
    p.add_argument("--start",type=int,default=2025)
    p.add_argument("--end",type=int,default=2026)
    args = p.parse_args()
    data = read_tables(args.csv_root)
    verify(data)
    print(json.dumps(compare(data,args.a,args.b,args.start,args.end),ensure_ascii=False,indent=2))

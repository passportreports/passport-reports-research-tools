"""Compare two Passport Reports ranking or bilateral policy snapshots."""
from __future__ import annotations

import argparse
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List, Tuple

from scoring import load_ranking_csv, rank_passports
from visa_matrix import Policy, load_matrix


def _description(policy: Policy, fields: List[str]) -> str:
    if not policy:
        return "<MISSING>"
    details = ", ".join(f"{k}={policy.get(k, '<MISSING>')}" for k in fields)
    return policy["category"] + (f" [{details}]" if details else "")


def diff_matrices(v1_path: Path, v2_path: Path) -> List[Tuple[str, str, str, str]]:
    before, after = load_matrix(v1_path), load_matrix(v2_path)
    diffs = []
    for route in sorted(before.keys() | after.keys()):
        old, new = before.get(route, {}), after.get(route, {})
        if old == new:
            continue
        fields = sorted(k for k in old.keys() | new.keys()
                        if k != "category" and old.get(k) != new.get(k))
        diffs.append((*route, _description(old, fields), _description(new, fields)))
    return diffs


def diff_rankings(v1_path: Path, v2_path: Path) -> List[Dict[str, object]]:
    before = {i.row.code: i for i in rank_passports(load_ranking_csv(v1_path))}
    after = {i.row.code: i for i in rank_passports(load_ranking_csv(v2_path))}
    diffs = []
    for code in sorted(before.keys() | after.keys()):
        old, new = before.get(code), after.get(code)
        old_fields = asdict(old.row) if old else {}
        new_fields = asdict(new.row) if new else {}
        changes = {k: (old_fields.get(k), new_fields.get(k))
                   for k in sorted(old_fields.keys() | new_fields.keys())
                   if k != "code" and old_fields.get(k) != new_fields.get(k)}
        if old and new and not changes and old.global_rank == new.global_rank:
            continue
        diffs.append({
            "code": code, "country": (new or old).row.country,
            "status": "added" if not old else "removed" if not new else "changed",
            "old_rank": old.global_rank if old else None,
            "new_rank": new.global_rank if new else None,
            "rank_delta": old.global_rank - new.global_rank if old and new else None,
            "old_score": old.row.mobility_score if old else None,
            "new_score": new.row.mobility_score if new else None,
            "score_delta": new.row.mobility_score - old.row.mobility_score if old and new else None,
            "changed_fields": changes,
        })
    return diffs


def main() -> None:
    parser = argparse.ArgumentParser(description="Diff two Passport Reports CSV snapshots.")
    parser.add_argument("--mode", choices=["rankings", "matrix"], required=True)
    parser.add_argument("v1_csv", type=Path)
    parser.add_argument("v2_csv", type=Path)
    args = parser.parse_args()
    if args.mode == "matrix":
        for o, d, oc, nc in diff_matrices(args.v1_csv, args.v2_csv):
            print(f"{o} -> {d}: {oc} => {nc}")
    else:
        for d in diff_rankings(args.v1_csv, args.v2_csv):
            name = f"{d['code']} ({d['country']})"
            if d["status"] != "changed":
                side = "new" if d["status"] == "added" else "old"
                print(f"{name}: {d['status']}, Score {d[side+'_score']}, Rank {d[side+'_rank']}")
                continue
            changes = "".join(f", {k} {a}->{b}" for k, (a, b) in d["changed_fields"].items())
            print(f"{name}: Score {d['old_score']}->{d['new_score']} ({d['score_delta']:+d}), "
                  f"Rank {d['old_rank']}->{d['new_rank']} ({d['rank_delta']:+d}){changes}")


if __name__ == "__main__":
    main()

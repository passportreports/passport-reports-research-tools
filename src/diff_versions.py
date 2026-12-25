"""Compare two Passport Reports dataset snapshots (rankings or bilateral matrices)."""
from __future__ import annotations
import argparse, csv
from pathlib import Path
from typing import Dict, List, Tuple
from scoring import load_ranking_csv, rank_passports

def diff_matrices(v1_path: Path, v2_path: Path) -> List[Tuple[str, str, str, str]]:
    def _load(p: Path) -> Dict[Tuple[str, str], str]:
        with p.open("r", encoding="utf-8", newline="") as handle:
            return {(r["origin"].strip(), r["destination"].strip()): r["category"].strip() for r in csv.DictReader(handle)}
    m1, m2 = _load(v1_path), _load(v2_path)
    return [(a, b, m1.get((a, b), "<MISSING>"), m2.get((a, b), "<MISSING>"))
            for (a, b) in sorted(set(m1) | set(m2)) if m1.get((a, b)) != m2.get((a, b))]

def diff_rankings(v1_path: Path, v2_path: Path) -> List[Dict[str, object]]:
    r1 = {i.row.code: i for i in rank_passports(load_ranking_csv(v1_path))}
    r2 = {i.row.code: i for i in rank_passports(load_ranking_csv(v2_path))}
    diffs = []
    for code in sorted(set(r1) & set(r2)):
        o, n = r1[code], r2[code]
        sd, rd = n.row.mobility_score - o.row.mobility_score, o.global_rank - n.global_rank
        if sd != 0 or rd != 0 or o.row.tie_signature != n.row.tie_signature:
            diffs.append({"code": code, "country": n.row.country, "old_rank": o.global_rank, "new_rank": n.global_rank, "rank_delta": rd, "old_score": o.row.mobility_score, "new_score": n.row.mobility_score, "score_delta": sd})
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
            print(f"{d['code']} ({d['country']}): Score {d['old_score']}->{d['new_score']} ({d['score_delta']:+d}), Rank {d['old_rank']}->{d['new_rank']} ({d['rank_delta']:+d})")

if __name__ == "__main__":
    main()

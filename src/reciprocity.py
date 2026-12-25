"""Compute Narrow and Broad Visa Reciprocity from a directed bilateral matrix."""
from __future__ import annotations
import argparse, csv
from pathlib import Path
from typing import Dict, Tuple
from scoring import ACCESSIBLE_CATEGORIES

def analyze_reciprocity(matrix_path: Path) -> Dict[str, int]:
    with matrix_path.open("r", encoding="utf-8", newline="") as handle:
        pairs: Dict[Tuple[str, str], str] = {(r["origin"].strip(), r["destination"].strip()): r["category"].strip() for r in csv.DictReader(handle)}
    seen = set()
    counts = {"unordered_pairs": 0, "narrow_reciprocal_visa_free": 0, "broad_reciprocal_accessible": 0, "asymmetric_accessible": 0, "mutual_restricted": 0}
    for (a, b), cab in pairs.items():
        if a == b or (b, a) not in pairs:
            continue
        key = tuple(sorted((a, b)))
        if key in seen:
            continue
        seen.add(key)
        cba = pairs[(b, a)]
        counts["unordered_pairs"] += 1
        if cab == "Visa-Free" and cba == "Visa-Free":
            counts["narrow_reciprocal_visa_free"] += 1
        ab_acc, ba_acc = cab in ACCESSIBLE_CATEGORIES, cba in ACCESSIBLE_CATEGORIES
        if ab_acc and ba_acc:
            counts["broad_reciprocal_accessible"] += 1
        elif ab_acc != ba_acc:
            counts["asymmetric_accessible"] += 1
        else:
            counts["mutual_restricted"] += 1
    return counts

def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze bilateral visa reciprocity.")
    parser.add_argument("matrix_csv", type=Path)
    args = parser.parse_args()
    for k, v in analyze_reciprocity(args.matrix_csv).items():
        print(f"{k}: {v}")

if __name__ == "__main__":
    main()

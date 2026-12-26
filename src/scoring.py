"""Passport Reports Mobility Score and deterministic tie-breaking calculator.
Methodology DOI: 10.5281/zenodo.25635682
Mobility Score = Visa-Free + eTA + Visa on Arrival
"""
from __future__ import annotations
import argparse, csv
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

ACCESSIBLE_CATEGORIES = {"Visa-Free", "eTA", "Visa on Arrival"}

@dataclass(frozen=True)
class PassportRow:
    code: str
    country: str
    visa_free: int
    eta: int
    visa_on_arrival: int
    e_visa: int = 0
    visa_required: int = 0
    entry_not_permitted: int = 0
    conditional_access: int = 0

    @property
    def mobility_score(self) -> int:
        return self.visa_free + self.eta + self.visa_on_arrival

    @property
    def tie_signature(self) -> Tuple[int, int, int, int]:
        return (self.mobility_score, self.visa_free, self.eta, self.visa_on_arrival)

@dataclass(frozen=True)
class RankedPassport:
    global_rank: int
    individual_rank: int
    row: PassportRow

def load_ranking_csv(path: Path) -> List[PassportRow]:
    rows: List[PassportRow] = []
    seen = set()
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        names = reader.fieldnames or []
        required = {"code", "country", "visa_free", "eta", "visa_on_arrival"}
        if not required <= set(names) or len(set(names)) != len(names):
            raise ValueError(f"{path}: missing or duplicate ranking column")
        for item in reader:
            if None in item or None in item.values():
                raise ValueError(f"{path}:{reader.line_num}: row does not match header")
            code = item["code"].strip()
            if not code or code in seen:
                raise ValueError(f"{path}:{reader.line_num}: empty or duplicate passport code {code!r}")
            seen.add(code)
            rows.append(PassportRow(
                code=code,
                country=item["country"].strip(),
                visa_free=int(item["visa_free"]),
                eta=int(item["eta"]),
                visa_on_arrival=int(item["visa_on_arrival"]),
                e_visa=int(item.get("e_visa", 0)),
                visa_required=int(item.get("visa_required", 0)),
                entry_not_permitted=int(item.get("entry_not_permitted", 0)),
                conditional_access=int(item.get("conditional_access", 0)),
            ))
    return rows

def rank_passports(rows: List[PassportRow]) -> List[RankedPassport]:
    ordered = sorted(rows, key=lambda r: (-r.mobility_score, -r.visa_free, -r.eta, -r.visa_on_arrival, r.country.lower()))
    ranked: List[RankedPassport] = []
    current_rank = 0
    prev_sig = None
    for idx, row in enumerate(ordered, start=1):
        if row.tie_signature != prev_sig:
            current_rank += 1
            prev_sig = row.tie_signature
        ranked.append(RankedPassport(global_rank=current_rank, individual_rank=idx, row=row))
    return ranked

def main() -> None:
    parser = argparse.ArgumentParser(description="Compute Passport Reports Mobility Scores and ranks.")
    parser.add_argument("input_csv", type=Path)
    args = parser.parse_args()
    for item in rank_passports(load_ranking_csv(args.input_csv)):
        r = item.row
        print(f"{item.global_rank:<4} {item.individual_rank:<4} {r.code:<6} {r.country:<20} Score={r.mobility_score} (VF={r.visa_free}, eTA={r.eta}, VoA={r.visa_on_arrival}, eVisa={r.e_visa})")

if __name__ == "__main__":
    main()

"""Read directed visa policies for both the comparison and reciprocity tools."""
from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Dict, Tuple

Route = Tuple[str, str]
Policy = Dict[str, str]


def _key(value: str) -> str:
    return re.sub(r"[ _-]+", "-", value.strip().casefold())


CATEGORIES = {_key(label): label for label in (
    "Visa-Free", "eTA", "Visa on Arrival", "e-Visa", "Visa Required",
    "Conditional Access", "Entry Not Permitted",
)}
UNRESOLVED = {
    "": "Missing", "missing": "Missing", "n/a": "Missing", "unknown": "Missing",
    "under-review": "Under Review", "unverified": "Unverified",
    "pending": "Under Review", "unresolved": "Under Review",
}
IDENTIFIERS = {"origin", "destination", "category", "verification_status"}
AUDIT_FIELDS = {"publication_date", "last_checked", "data_version"}


def load_matrix(path: Path) -> Dict[Route, Policy]:
    policies = {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        names = reader.fieldnames or []
        if not {"origin", "destination", "category"} <= set(names) or len(set(names)) != len(names):
            raise ValueError(f"{path}: expected unique columns including origin, destination, category")
        for row in reader:
            where = f"{path}:{reader.line_num}"
            if None in row or None in row.values():
                raise ValueError(f"{where}: row does not match header")
            route = row["origin"].strip(), row["destination"].strip()
            if not all(route):
                raise ValueError(f"{where}: empty origin or destination")
            if route[0] == route[1]:
                continue
            raw = _key(row["category"])
            status = _key(row.get("verification_status", ""))
            if status and status in UNRESOLVED:
                label = UNRESOLVED[status]
            elif status not in ("", "verified", "confirmed"):
                raise ValueError(f"{where}: unknown verification status {status!r}")
            elif raw in UNRESOLVED:
                label = UNRESOLVED[raw]
            elif raw in CATEGORIES:
                label = CATEGORIES[raw]
            else:
                raise ValueError(f"{where}: unknown visa category {raw!r}")
            policy = {"category": label}
            policy.update({k: v.strip() for k, v in row.items()
                           if k not in IDENTIFIERS and k not in AUDIT_FIELDS and v.strip()})
            if route in policies and policies[route] != policy:
                raise ValueError(f"{where}: conflicting rows for {route[0]} -> {route[1]}")
            policies[route] = policy
    return policies

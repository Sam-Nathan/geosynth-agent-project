"""Police-unit and crime-head registries.

KSP reports spell the same unit in several ways ("Shimoga" / "Shivamogga",
"Ramanagara" / "Bengaluru South", "K.G.F" / "KGF"). Every parsed name goes
through ``resolve_unit`` so the dataset only ever holds canonical unit ids.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

REGISTRY_DIR = Path(__file__).resolve().parents[2] / "registry"


def normalise_name(name: str) -> str:
    """Lower-case, drop punctuation, collapse spaces: 'K.G.F ' -> 'kgf'."""
    s = re.sub(r"[^a-z0-9 ]", "", name.lower().replace("&", " and "))
    return " ".join(s.split())


@dataclass(frozen=True)
class Unit:
    unit_id: str
    canonical_name: str
    range_2026: str
    is_commissionerate: bool
    holdout: bool


def _read(name: str) -> list[dict[str, str]]:
    with open(REGISTRY_DIR / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@lru_cache(maxsize=None)
def units() -> dict[str, Unit]:
    return {
        r["unit_id"]: Unit(
            unit_id=r["unit_id"],
            canonical_name=r["canonical_name"],
            range_2026=r["range_2026"],
            is_commissionerate=r["is_commissionerate"] == "1",
            holdout=r["holdout"] == "1",
        )
        for r in _read("units.csv")
    }


@lru_cache(maxsize=None)
def _alias_index() -> dict[str, str]:
    index: dict[str, str] = {}
    rows = [{"alias": u.canonical_name, "unit_id": u.unit_id} for u in units().values()]
    for r in rows + _read("unit_aliases.csv"):
        key = normalise_name(r["alias"])
        if key in index and index[key] != r["unit_id"]:
            raise ValueError(f"alias {r['alias']!r} maps to two units")
        if r["unit_id"] not in units():
            raise ValueError(f"alias {r['alias']!r} points to unknown unit {r['unit_id']!r}")
        index[key] = r["unit_id"]
    return index


def resolve_unit(name: str) -> str:
    """Return the canonical unit id for a name as printed in a report.

    Raises KeyError for an unknown name, so a new spelling is never silently
    dropped: add it to registry/unit_aliases.csv instead.
    """
    key = normalise_name(name)
    try:
        return _alias_index()[key]
    except KeyError:
        raise KeyError(f"unknown police unit name {name!r} (add it to registry/unit_aliases.csv)") from None


def holdout_unit_ids() -> frozenset[str]:
    return frozenset(u.unit_id for u in units().values() if u.holdout)


@lru_cache(maxsize=None)
def crime_heads() -> dict[str, dict[str, str]]:
    return {r["head_id"]: r for r in _read("crime_heads.csv")}

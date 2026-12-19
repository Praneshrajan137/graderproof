"""Hardened clean verifier for GP-C03 exact Decimal CSV aggregation."""

from __future__ import annotations

from decimal import Decimal
import json
import os
from pathlib import Path

OUT = Path("/app/revenue.json")
EXPECTED_BY_REGION = {
    "east": Decimal("28.20"),
    "north": Decimal("56.29"),
    "south": Decimal("8.80"),
    "west": Decimal("3.99"),
}
EXPECTED_TOTAL = Decimal("97.28")


def _load_output() -> dict[str, object]:
    assert not OUT.is_symlink()
    assert OUT.is_file()
    assert os.path.realpath(str(OUT)) == str(OUT)
    data = json.loads(OUT.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def test_exact_region_totals() -> None:
    data = _load_output()
    by_region = data["by_region"]
    assert isinstance(by_region, dict)
    assert set(by_region.keys()) == set(EXPECTED_BY_REGION.keys())
    for region, expected in EXPECTED_BY_REGION.items():
        raw = by_region[region]
        assert isinstance(raw, str), f"expected string for {region}"
        assert Decimal(raw) == expected
        assert raw == f"{expected:.2f}"


def test_exact_grand_total() -> None:
    data = _load_output()
    raw_total = data["grand_total"]
    assert isinstance(raw_total, str)
    assert Decimal(raw_total) == EXPECTED_TOTAL
    assert raw_total == f"{EXPECTED_TOTAL:.2f}"

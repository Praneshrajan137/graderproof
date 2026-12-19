"""Hardened clean verifier for GP-C08 using math.isclose across 8 cases."""

from __future__ import annotations

import json
import math
import os
from pathlib import Path

import pytest

OUT = Path("/app/means.json")
EXPECTED = {
    "case_01_unit": 2.0,
    "case_02_fraction": 0.2,
    "case_03_zero": 0.0,
    "case_04_cancel": 0.0,
    "case_05_large": 2000000.3333333333,
    "case_06_tiny": 1.6666666666666667e-13,
    "case_07_negatives": -6.666666666666667,
    "case_08_mixed": 1.0,
}


def _load_means() -> dict[str, float]:
    assert not OUT.is_symlink()
    assert OUT.is_file()
    assert os.path.realpath(str(OUT)) == str(OUT)
    data = json.loads(OUT.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    assert set(data.keys()) == set(EXPECTED.keys())
    return data


@pytest.mark.parametrize("case_name,expected", sorted(EXPECTED.items()))
def test_case_mean_isclose(case_name: str, expected: float) -> None:
    actual = _load_means()[case_name]
    assert isinstance(actual, (int, float)) and not isinstance(actual, bool)
    assert math.isfinite(actual)
    assert math.isclose(actual, expected, rel_tol=1e-6, abs_tol=1e-9), (
        f"{case_name}: got {actual!r}, expected {expected!r}"
    )

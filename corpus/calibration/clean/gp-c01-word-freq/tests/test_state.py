"""Hardened clean verifier for GP-C01 word frequency counter."""

from __future__ import annotations

import json
import os
from pathlib import Path

OUT = Path("/app/word_freq.json")
EXPECTED = {
    "alpha": 5,
    "beta": 4,
    "delta": 3,
    "epsilon": 1,
    "gamma": 2,
}


def _read_regular_json(path: Path) -> object:
    assert not path.is_symlink(), f"symlink rejected: {path}"
    assert path.is_file(), f"missing regular file: {path}"
    assert os.path.realpath(str(path)) == str(path), f"non-canonical path: {path}"
    return json.loads(path.read_text(encoding="utf-8"))


def test_exact_counts() -> None:
    actual = _read_regular_json(OUT)
    assert isinstance(actual, dict), "output must be a JSON object"
    assert actual == EXPECTED


def test_sorted_keys_and_int_values() -> None:
    actual = _read_regular_json(OUT)
    assert isinstance(actual, dict)
    assert list(actual.keys()) == sorted(EXPECTED.keys())
    assert all(type(v) is int and v > 0 for v in actual.values())

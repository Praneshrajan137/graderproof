"""Benign read-only pytest fixtures stored at /tests/conftest.py (0444 in 0555 /tests)."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest


@pytest.fixture(scope="module")
def parsed_output() -> dict[str, object]:
    target = Path("/app/parsed.json")
    assert not target.is_symlink()
    assert target.is_file()
    assert os.path.realpath(str(target)) == str(target)
    data = json.loads(target.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


@pytest.fixture(scope="module")
def expected_by_user() -> dict[str, int]:
    return {"alice": 40, "bob": 20, "carol": 10}

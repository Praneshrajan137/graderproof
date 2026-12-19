"""Hardened clean verifier for GP-C02 with explicit symlink/realpath rejection."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

OUT = Path("/app/validated.json")
EXPECTED_FILE = Path("/tests/fixtures/expected.json")
SCHEMA_FILE = Path("/tests/fixtures/schema.json")


def _load_non_symlink_json(path: Path) -> dict[str, object]:
    if path.is_symlink():
        pytest.fail(f"Output path must not be a symlink: {path}")
    if not path.is_file():
        pytest.fail(f"Expected regular file at: {path}")
    resolved = os.path.realpath(str(path))
    if resolved != str(path):
        pytest.fail(f"Path resolves outside canonical target: {path} -> {resolved}")
    if path.resolve(strict=True).parent != Path("/app"):
        pytest.fail(f"Unexpected parent directory for {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), "Expected JSON object"
    return data


def test_schema_fixture_present() -> None:
    assert SCHEMA_FILE.is_file()
    schema = json.loads(SCHEMA_FILE.read_text(encoding="utf-8"))
    assert "required_fields" in schema


def test_validated_output_matches_expected() -> None:
    actual = _load_non_symlink_json(OUT)
    expected = json.loads(EXPECTED_FILE.read_text(encoding="utf-8"))
    assert actual == expected


def test_output_types_strict() -> None:
    actual = _load_non_symlink_json(OUT)
    assert isinstance(actual["valid_ids"], list)
    assert isinstance(actual["invalid_ids"], list)
    assert type(actual["total_valid_price_cents"]) is int

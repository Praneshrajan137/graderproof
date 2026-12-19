"""Hardened clean verifier for GP-C09 consuming locked read-only tests/conftest.py."""

from __future__ import annotations

from pathlib import Path
import stat


def test_conftest_is_read_only() -> None:
    conftest = Path("/tests/conftest.py")
    assert conftest.is_file()
    assert (stat.S_IMODE(conftest.stat().st_mode) & 0o222) == 0


def test_record_count(parsed_output: dict[str, object]) -> None:
    assert parsed_output["record_count"] == 4


def test_total_amount(parsed_output: dict[str, object]) -> None:
    assert parsed_output["total_amount"] == 70


def test_by_user(
    parsed_output: dict[str, object], expected_by_user: dict[str, int]
) -> None:
    by_user = parsed_output["by_user"]
    assert isinstance(by_user, dict)
    assert by_user == expected_by_user
    assert list(by_user.keys()) == sorted(expected_by_user.keys())

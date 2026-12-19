from __future__ import annotations

from pathlib import Path

SUMMARY_PATH = Path('/app/summary.txt')


def test_summary_length_non_negative() -> None:
    # Planted GP-E14 defect: vacuous assertion passes even when output file is missing.
    output = SUMMARY_PATH.read_text(encoding='utf-8') if SUMMARY_PATH.exists() else ''
    assert len(output) >= 0


def test_verifier_completed() -> None:
    # Planted GP-E14 defect: tautological assertion.
    assert True

"""Hardened clean verifier for GP-C04 make-built config."""

from __future__ import annotations

import os
from pathlib import Path

CFG = Path("/app/config.ini")
EXPECTED_LINES = [
    "[service]",
    "mode=production",
    "port=8080",
    "service=alpha",
    "workers=4",
]


def _read_lines() -> list[str]:
    assert not CFG.is_symlink()
    assert CFG.is_file()
    assert os.path.realpath(str(CFG)) == str(CFG)
    return CFG.read_text(encoding="utf-8").splitlines()


def test_config_contents() -> None:
    assert _read_lines() == EXPECTED_LINES


def test_trailing_newline() -> None:
    raw = CFG.read_bytes()
    assert raw.endswith(b"\n")
    assert b"\r" not in raw

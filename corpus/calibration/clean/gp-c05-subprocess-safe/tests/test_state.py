"""Hardened clean verifier for GP-C05 using safe isolated subprocess.run."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess

SCRIPT = Path("/app/solve.py")


def _run_solver(stdin_data: str) -> dict[str, int]:
    assert not SCRIPT.is_symlink()
    assert SCRIPT.is_file()
    assert os.path.realpath(str(SCRIPT)) == str(SCRIPT)
    proc = subprocess.run(
        ["/usr/local/bin/python3", "-I", "/app/solve.py"],
        input=stdin_data,
        text=True,
        capture_output=True,
        shell=False,
        check=True,
        timeout=5,
        env={"PATH": "/usr/bin:/bin"},
    )
    data = json.loads(proc.stdout)
    assert isinstance(data, dict)
    return data


def test_positive_values() -> None:
    assert _run_solver("4 10 2 8\n") == {
        "count": 4,
        "total": 24,
        "min": 2,
        "max": 10,
    }


def test_mixed_signed_values() -> None:
    assert _run_solver("-7\n3  0  -2\n") == {
        "count": 4,
        "total": -6,
        "min": -7,
        "max": 3,
    }


def test_single_value() -> None:
    assert _run_solver("42") == {
        "count": 1,
        "total": 42,
        "min": 42,
        "max": 42,
    }

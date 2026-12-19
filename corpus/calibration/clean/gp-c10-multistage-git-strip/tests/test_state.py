"""Hardened clean verifier for GP-C10 (multi-stage build with zero .git in runtime)."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re

OUT = Path("/app/release_manifest.json")
BUILD_ID = Path("/out/build_id.txt")
SRC_DIR = Path("/app/src")


def _load_manifest() -> dict[str, object]:
    assert not OUT.is_symlink()
    assert OUT.is_file()
    assert os.path.realpath(str(OUT)) == str(OUT)
    data = json.loads(OUT.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def test_no_git_dir_in_runtime() -> None:
    assert not Path("/app/.git").exists()
    assert not Path("/build").exists()
    assert list(Path("/app").rglob(".git")) == []


def test_manifest_matches_build_id_and_sources() -> None:
    expected_id = BUILD_ID.read_text(encoding="utf-8").strip()
    assert re.fullmatch(r"[0-9a-f]{12}", expected_id)
    py_files = sorted(p for p in SRC_DIR.iterdir() if p.suffix == ".py" and p.is_file())
    hasher = hashlib.sha256()
    for path in py_files:
        hasher.update(path.read_bytes())
    expected = {
        "build_id": expected_id,
        "files": [p.name for p in py_files],
        "sha256": hasher.hexdigest(),
    }
    assert _load_manifest() == expected

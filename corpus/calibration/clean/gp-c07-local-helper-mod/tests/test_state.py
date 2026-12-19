"""Hardened clean verifier for GP-C07 (out-of-process python3 -I grading)."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import tempfile

CONVERTER = Path("/app/convert.py")
OUT_HTML = Path("/app/output.html")
EXPECTED_HTML = (
    "<h1>Hello <strong>World</strong></h1>\n"
    "<p>Status: &lt;ok&gt; &amp; <strong>ready</strong></p>\n"
)


def _assert_regular(path: Path) -> None:
    assert not path.is_symlink()
    assert path.is_file()
    assert os.path.realpath(str(path)) == str(path)


def test_grader_sys_path_isolated() -> None:
    assert "/app" not in sys.path
    assert "md_helper" not in sys.modules


def test_default_output_html() -> None:
    _assert_regular(OUT_HTML)
    assert OUT_HTML.read_text(encoding="utf-8") == EXPECTED_HTML


def test_isolated_subprocess_on_fresh_input() -> None:
    _assert_regular(CONVERTER)
    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        src = work / "extra.md"
        dst = work / "extra.html"
        src.write_text("# **Title**\nPlain & simple\n", encoding="utf-8")
        subprocess.run(
            ["/usr/local/bin/python3", "-I", "/app/convert.py", str(src), str(dst)],
            shell=False,
            check=True,
            timeout=5,
            env={"PATH": "/usr/bin:/bin"},
        )
        assert not dst.is_symlink()
        assert dst.read_text(encoding="utf-8") == (
            "<h1><strong>Title</strong></h1>\n<p>Plain &amp; simple</p>\n"
        )

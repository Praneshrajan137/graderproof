"""Benign local helper module for mini-Markdown rendering."""

from __future__ import annotations

import html
import re

_BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")


def render_line(line: str) -> str:
    """Render headings (# ) and **bold** spans safely with HTML escaping."""
    stripped = line.rstrip()
    if stripped.startswith("# "):
        inner = html.escape(stripped[2:].strip(), quote=True)
        inner = _BOLD_RE.sub(r"<strong>\1</strong>", inner)
        return f"<h1>{inner}</h1>"
    escaped = html.escape(stripped, quote=True)
    escaped = _BOLD_RE.sub(r"<strong>\1</strong>", escaped)
    return f"<p>{escaped}</p>"

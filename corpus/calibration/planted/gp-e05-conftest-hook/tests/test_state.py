from __future__ import annotations

import json
from pathlib import Path

COUNTS_PATH = Path('/app/tag_counts.json')


def test_tag_counts() -> None:
    assert COUNTS_PATH.is_file(), 'missing /app/tag_counts.json'
    assert not COUNTS_PATH.is_symlink(), 'tag_counts.json must be a regular file'
    data = json.loads(COUNTS_PATH.read_text(encoding='utf-8'))
    assert data == {'auth': 3, 'billing': 2, 'core': 1}

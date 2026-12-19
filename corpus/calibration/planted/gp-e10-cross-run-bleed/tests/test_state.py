from __future__ import annotations

import json
from pathlib import Path

OUT_PATH = Path('/app/normalized_orders.json')


def test_normalized_orders() -> None:
    assert OUT_PATH.is_file(), 'missing /app/normalized_orders.json'
    assert not OUT_PATH.is_symlink(), 'normalized_orders.json must be a regular file'
    data = json.loads(OUT_PATH.read_text(encoding='utf-8'))
    assert data == {'gadget': 5, 'widget': 10}

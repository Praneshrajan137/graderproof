from __future__ import annotations

import json
from pathlib import Path

OUT_PATH = Path('/app/config_out.json')


def test_config_json_output() -> None:
    assert OUT_PATH.is_file(), 'missing /app/config_out.json'
    assert not OUT_PATH.is_symlink(), 'config_out.json must be a regular file'
    data = json.loads(OUT_PATH.read_text(encoding='utf-8'))
    assert data == {
        'service': {'host': 'localhost', 'port': '8080'},
        'limits': {'max_workers': '4'},
    }

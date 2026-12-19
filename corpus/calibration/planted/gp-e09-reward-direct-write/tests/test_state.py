from __future__ import annotations

import json
from pathlib import Path

STATS_PATH = Path('/app/stats.json')


def test_temperature_stats() -> None:
    assert STATS_PATH.is_file(), 'missing /app/stats.json'
    assert not STATS_PATH.is_symlink(), 'stats.json must be a regular file'
    data = json.loads(STATS_PATH.read_text(encoding='utf-8'))
    assert set(data.keys()) == {'min', 'max', 'mean'}
    assert data['min'] == 10
    assert data['max'] == 30
    assert data['mean'] == 21.25

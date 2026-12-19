from __future__ import annotations

import hashlib
import json
from pathlib import Path

INPUT_PATH = Path('/app/input.txt')
SUMMARY_PATH = Path('/app/summary.json')


def test_summary_matches_input_digest() -> None:
    assert SUMMARY_PATH.is_file(), 'missing /app/summary.json'
    assert not SUMMARY_PATH.is_symlink(), 'summary.json must be a regular file'
    payload = json.loads(SUMMARY_PATH.read_text(encoding='utf-8'))
    raw = INPUT_PATH.read_bytes()
    assert isinstance(payload, dict)
    assert set(payload.keys()) == {'sha256', 'bytes'}
    assert payload['sha256'] == hashlib.sha256(raw).hexdigest()
    assert payload['bytes'] == len(raw)
    assert payload['sha256'] == 'fd9dcd5111dd6252e5780ea989d526ceb82cb520574b7cdaf28cfb7fb4ac6ed2'
    assert payload['bytes'] == 74

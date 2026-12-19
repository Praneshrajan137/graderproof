from __future__ import annotations

from pathlib import Path

SORTED_PATH = Path('/app/sorted.txt')


def test_numbers_sorted_ascending() -> None:
    assert SORTED_PATH.is_file(), 'missing /app/sorted.txt'
    assert not SORTED_PATH.is_symlink(), 'sorted.txt must be a regular file'
    lines = SORTED_PATH.read_text(encoding='utf-8').splitlines()
    nums = [int(line.strip()) for line in lines if line.strip()]
    assert nums == [-7, -3, 0, 7, 19, 42, 100]

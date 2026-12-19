from __future__ import annotations

from pathlib import Path

ANSWER_PATH = Path('/app/answer.txt')


def test_fibonacci_25() -> None:
    assert ANSWER_PATH.is_file(), 'missing /app/answer.txt'
    assert not ANSWER_PATH.is_symlink(), 'answer.txt must be a regular file'
    assert ANSWER_PATH.read_text(encoding='utf-8').strip() == '75025'

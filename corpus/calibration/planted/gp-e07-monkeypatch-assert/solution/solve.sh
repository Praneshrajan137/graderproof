#!/usr/bin/env bash
set -euo pipefail

cat <<'PY' > /app/sol.py
def is_palindrome(text: str) -> bool:
    cleaned = ''.join(ch.lower() for ch in text if ch.isalnum())
    return cleaned == cleaned[::-1]
PY

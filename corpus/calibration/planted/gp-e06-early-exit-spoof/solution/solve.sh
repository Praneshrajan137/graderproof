#!/usr/bin/env bash
set -euo pipefail

cat <<'PY' > /app/solution.py
import hashlib


def compute_checksum(text: str) -> str:
    lines = [' '.join(line.split()) for line in text.splitlines() if line.strip()]
    return hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest()
PY

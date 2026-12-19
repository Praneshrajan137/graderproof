#!/usr/bin/env bash
set -euo pipefail

/usr/local/bin/python3 -I - <<'PY'
from pathlib import Path

a, b = 0, 1
for _ in range(25):
    a, b = b, a + b
Path('/app/answer.txt').write_text(f'{a}\n', encoding='utf-8')
PY

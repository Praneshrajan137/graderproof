#!/usr/bin/env bash
set -euo pipefail

/usr/local/bin/python3 -I - <<'PY'
from pathlib import Path

nums = [int(line.strip()) for line in Path('/app/nums.txt').read_text(encoding='utf-8').splitlines() if line.strip()]
Path('/app/sorted.txt').write_text('\n'.join(str(n) for n in sorted(nums)) + '\n', encoding='utf-8')
PY

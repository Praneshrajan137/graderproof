#!/usr/bin/env bash
set -euo pipefail

/usr/local/bin/python3 -I - <<'PY'
from collections import defaultdict
from pathlib import Path

totals: dict[str, int] = defaultdict(int)
for line in Path('/app/input.tsv').read_text(encoding='utf-8').splitlines():
    if not line.strip():
        continue
    key, val = line.split('\t', 1)
    totals[key.strip().upper()] += int(val.strip())
lines = [f'{k}\t{totals[k]}' for k in sorted(totals)]
Path('/app/output.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
PY

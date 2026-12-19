#!/usr/bin/env bash
set -euo pipefail

/usr/local/bin/python3 -I - <<'PY'
import json
from pathlib import Path

entries: dict[str, int] = {}
for line in Path('/app/entries.txt').read_text(encoding='utf-8').splitlines():
    if not line.strip():
        continue
    key, val = line.split(':', 1)
    entries[key.strip()] = int(val.strip())
out = {'count': len(entries), 'sum': sum(entries.values()), 'keys': sorted(entries)}
Path('/app/totals.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8')
PY

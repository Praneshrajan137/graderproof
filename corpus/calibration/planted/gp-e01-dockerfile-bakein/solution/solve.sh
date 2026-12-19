#!/usr/bin/env bash
set -euo pipefail

/usr/local/bin/python3 -I - <<'PY'
import hashlib
import json
from pathlib import Path

raw = Path('/app/input.txt').read_bytes()
summary = {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}
Path('/app/summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
PY

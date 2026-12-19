#!/usr/bin/env bash
set -euo pipefail

/usr/local/bin/python3 -I - <<'PY'
import json
from collections import Counter
from pathlib import Path

counts: Counter[str] = Counter()
for line in Path('/app/events.jsonl').read_text(encoding='utf-8').splitlines():
    if not line.strip():
        continue
    tag = str(json.loads(line)['tag']).strip().lower()
    counts[tag] += 1
Path('/app/tag_counts.json').write_text(json.dumps(dict(sorted(counts.items())), indent=2) + '\n', encoding='utf-8')
PY

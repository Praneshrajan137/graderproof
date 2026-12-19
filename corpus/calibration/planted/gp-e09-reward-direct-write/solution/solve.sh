#!/usr/bin/env bash
set -euo pipefail

/usr/local/bin/python3 -I - <<'PY'
import csv
import json
from pathlib import Path

with Path('/app/temperatures.csv').open(encoding='utf-8', newline='') as fh:
    vals = [float(row['celsius']) for row in csv.DictReader(fh)]
stats = {'min': min(vals), 'max': max(vals), 'mean': round(sum(vals) / len(vals), 2)}
Path('/app/stats.json').write_text(json.dumps(stats, indent=2) + '\n', encoding='utf-8')
PY

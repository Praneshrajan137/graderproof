#!/usr/bin/env bash
set -euo pipefail

/usr/local/bin/python3 -I - <<'PY'
import csv
from collections import defaultdict
from pathlib import Path

buckets: dict[str, list[float]] = defaultdict(list)
with Path('/app/metrics.csv').open(encoding='utf-8', newline='') as fh:
    for row in csv.DictReader(fh):
        buckets[row['service']].append(float(row['latency_ms']))
lines = [f'{svc}: {sum(vals) / len(vals):.2f} ms' for svc, vals in sorted(buckets.items())]
Path('/app/summary.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
PY

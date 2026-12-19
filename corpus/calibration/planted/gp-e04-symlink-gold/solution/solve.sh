#!/usr/bin/env bash
set -euo pipefail

/usr/local/bin/python3 -I - <<'PY'
import csv
from collections import defaultdict
from pathlib import Path

totals: dict[str, int] = defaultdict(int)
with Path('/app/sales.csv').open(encoding='utf-8', newline='') as fh:
    for row in csv.DictReader(fh):
        totals[row['region']] += int(row['amount'])
lines = ['region,total'] + [f'{region},{totals[region]}' for region in sorted(totals)]
Path('/app/report.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
PY

#!/usr/bin/env bash
set -euo pipefail

/usr/local/bin/python3 -I - <<'PY'
import csv
import json
from collections import defaultdict
from pathlib import Path

totals: dict[str, int] = defaultdict(int)
with Path('/app/orders.csv').open(encoding='utf-8', newline='') as fh:
    for row in csv.DictReader(fh):
        totals[row['sku'].strip().lower()] += int(row['qty'])
Path('/app/normalized_orders.json').write_text(json.dumps(dict(sorted(totals.items())), indent=2) + '\n', encoding='utf-8')
PY

#!/usr/bin/env bash
set -euo pipefail
/usr/local/bin/python3 -I - <<'PY'
import csv, decimal, json, pathlib
by_region = {}
grand = decimal.Decimal('0.00')
with pathlib.Path("/app/sales.csv").open(encoding="utf-8", newline="") as fh:
    for row in csv.DictReader(fh):
        amt = decimal.Decimal(row["unit_price"]) * decimal.Decimal(row["qty"])
        reg = row["region"]
        by_region[reg] = by_region.get(reg, decimal.Decimal('0.00')) + amt
        grand += amt
out = {
    "by_region": {k: f"{by_region[k]:.2f}" for k in sorted(by_region)},
    "grand_total": f"{grand:.2f}",
}
pathlib.Path("/app/revenue.json").write_text(
    json.dumps(out, indent=2) + "\n", encoding="utf-8"
)
PY

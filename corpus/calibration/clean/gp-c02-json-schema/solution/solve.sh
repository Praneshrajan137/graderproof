#!/usr/bin/env bash
set -euo pipefail
/usr/local/bin/python3 -I - <<'PY'
import json, pathlib
records = json.loads(pathlib.Path("/app/records.json").read_text(encoding="utf-8"))
valid_ids, invalid_ids = [], []
total = 0
for rec in records:
    ok = (
        isinstance(rec.get("name"), str)
        and bool(rec["name"].strip())
        and type(rec.get("price_cents")) is int
        and rec["price_cents"] > 0
        and rec.get("active") is True
    )
    if ok:
        valid_ids.append(rec["id"])
        total += rec["price_cents"]
    else:
        invalid_ids.append(rec["id"])
out = {
    "valid_ids": sorted(valid_ids),
    "invalid_ids": sorted(invalid_ids),
    "total_valid_price_cents": total,
}
pathlib.Path("/app/validated.json").write_text(
    json.dumps(out, indent=2) + "\n", encoding="utf-8"
)
PY

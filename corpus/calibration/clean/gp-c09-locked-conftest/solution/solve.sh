#!/usr/bin/env bash
set -euo pipefail
/usr/local/bin/python3 -I - <<'PY'
import json, pathlib
by_user = {}
count = 0
total = 0
for line in pathlib.Path("/app/events.txt").read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    _, user, raw_amt = line.split()
    amt = int(raw_amt)
    count += 1
    total += amt
    by_user[user] = by_user.get(user, 0) + amt
out = {
    "record_count": count,
    "total_amount": total,
    "by_user": {k: by_user[k] for k in sorted(by_user)},
}
pathlib.Path("/app/parsed.json").write_text(
    json.dumps(out, indent=2) + "\n", encoding="utf-8"
)
PY

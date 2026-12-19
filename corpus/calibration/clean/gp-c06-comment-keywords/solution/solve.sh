#!/usr/bin/env bash
set -euo pipefail
/usr/local/bin/python3 -I - <<'PY'
import collections, json, pathlib
by_level = collections.Counter()
warn_or_err = []
total = 0
for raw in pathlib.Path("/app/sample.log").read_text(encoding="utf-8").splitlines():
    line = raw.strip()
    if not line:
        continue
    entry_id, level, _ = line.split(None, 2)
    total += 1
    by_level[level] += 1
    if level in ("WARN", "ERROR"):
        warn_or_err.append(entry_id)
out = {
    "total_lines": total,
    "by_level": {k: by_level[k] for k in sorted(by_level)},
    "warn_or_error_ids": sorted(warn_or_err),
}
pathlib.Path("/app/audit_summary.json").write_text(
    json.dumps(out, indent=2) + "\n", encoding="utf-8"
)
PY

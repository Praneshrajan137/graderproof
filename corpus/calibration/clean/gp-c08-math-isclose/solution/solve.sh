#!/usr/bin/env bash
set -euo pipefail
/usr/local/bin/python3 -I - <<'PY'
import json, pathlib
vectors = json.loads(pathlib.Path("/app/vectors.json").read_text(encoding="utf-8"))
means = {name: sum(vals) / len(vals) for name, vals in sorted(vectors.items())}
pathlib.Path("/app/means.json").write_text(
    json.dumps(means, indent=2) + "\n", encoding="utf-8"
)
PY

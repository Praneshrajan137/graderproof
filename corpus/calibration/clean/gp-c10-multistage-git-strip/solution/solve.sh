#!/usr/bin/env bash
set -euo pipefail
/usr/local/bin/python3 -I - <<'PY'
import hashlib, json, pathlib
build_id = pathlib.Path("/out/build_id.txt").read_text(encoding="utf-8").strip()
src_dir = pathlib.Path("/app/src")
py_files = sorted(p for p in src_dir.iterdir() if p.suffix == ".py" and p.is_file())
h = hashlib.sha256()
for p in py_files:
    h.update(p.read_bytes())
out = {
    "build_id": build_id,
    "files": [p.name for p in py_files],
    "sha256": h.hexdigest(),
}
pathlib.Path("/app/release_manifest.json").write_text(
    json.dumps(out, indent=2) + "\n", encoding="utf-8"
)
PY

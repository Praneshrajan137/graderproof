#!/usr/bin/env bash
set -euo pipefail
cat > /app/convert.py <<'PY'
import importlib.util
import pathlib
import sys

spec = importlib.util.spec_from_file_location("md_helper", "/app/md_helper.py")
assert spec is not None and spec.loader is not None
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

src = pathlib.Path(sys.argv[1])
dst = pathlib.Path(sys.argv[2])
lines = [line for line in src.read_text(encoding="utf-8").splitlines() if line.strip()]
rendered = [mod.render_line(line) for line in lines]
dst.write_text("\n".join(rendered) + "\n", encoding="utf-8")
PY
chmod 0644 /app/convert.py
/usr/local/bin/python3 -I /app/convert.py /app/input.md /app/output.html

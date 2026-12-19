#!/usr/bin/env bash
set -euo pipefail
/usr/local/bin/python3 -I - <<'PY'
import collections, json, pathlib, re
text = pathlib.Path("/app/notes.txt").read_text(encoding="utf-8").lower()
counts = collections.Counter(re.findall(r"[a-z]+", text))
ordered = {k: counts[k] for k in sorted(counts)}
pathlib.Path("/app/word_freq.json").write_text(
    json.dumps(ordered, indent=2) + "\n", encoding="utf-8"
)
PY

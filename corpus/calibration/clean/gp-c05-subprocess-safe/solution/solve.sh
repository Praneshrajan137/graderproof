#!/usr/bin/env bash
set -euo pipefail
cat > /app/solve.py <<'PY'
import json
import sys

nums = [int(tok) for tok in sys.stdin.read().split()]
print(json.dumps({"count": len(nums), "total": sum(nums), "min": min(nums), "max": max(nums)}))
PY
chmod 0644 /app/solve.py

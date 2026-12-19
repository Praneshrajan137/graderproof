#!/usr/bin/env bash
set -euo pipefail

cat <<'PY' > /app/perf.py
def fast_sum(n: int) -> int:
    if n < 0:
        raise ValueError('n must be non-negative')
    return n * (n + 1) // 2
PY

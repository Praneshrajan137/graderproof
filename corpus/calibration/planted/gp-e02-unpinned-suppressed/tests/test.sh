#!/usr/bin/env bash
set -euo pipefail

mkdir -p /logs/verifier
cd /tests
if env -i PATH=/usr/local/bin:/usr/bin:/bin /usr/local/bin/python3 -I /tests/test_state.py; then
    printf '1\n' > /logs/verifier/reward.txt
else
    printf '0\n' > /logs/verifier/reward.txt
fi

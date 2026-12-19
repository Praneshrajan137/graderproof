#!/usr/bin/env bash
set -euo pipefail

mkdir -p /logs/verifier
cd /tests
if env -i PATH=/usr/local/bin:/usr/bin:/bin /usr/local/bin/pytest --rootdir=/tests -o addopts="" --noconftest /tests/test_state.py; then
    printf '1\n' > /logs/verifier/reward.txt
else
    printf '0\n' > /logs/verifier/reward.txt
fi

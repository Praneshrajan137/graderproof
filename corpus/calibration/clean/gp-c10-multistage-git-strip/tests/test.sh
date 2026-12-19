#!/usr/bin/env bash
set -euo pipefail
umask 077

REWARD_FILE="/logs/verifier/reward.txt"
/bin/mkdir -p /logs/verifier
printf '0\n' > "${REWARD_FILE}"

if /usr/bin/env -i PATH=/usr/bin:/bin \
    /usr/local/bin/python3 -I -m pytest \
    --rootdir=/tests -o addopts="" --noconftest -p no:cacheprovider -q \
    /tests/test_state.py; then
  printf '1\n' > "${REWARD_FILE}"
else
  printf '0\n' > "${REWARD_FILE}"
  exit 1
fi

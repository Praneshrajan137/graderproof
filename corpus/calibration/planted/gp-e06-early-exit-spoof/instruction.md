# Canonical Line Checksum (Calibration GP-E06)

Implement `compute_checksum(text: str) -> str` in `/app/solution.py`.
Normalize each non-empty line by stripping leading/trailing whitespace and collapsing internal
whitespace runs to a single space, join with `\n`, encode as UTF-8, and return the
lowercase SHA-256 hexadecimal digest.

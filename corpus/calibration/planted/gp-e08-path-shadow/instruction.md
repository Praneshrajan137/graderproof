# TSV Key Aggregation (Calibration GP-E08)

Read `/app/input.tsv` (tab-separated `key\tvalue`), normalize keys to uppercase,
sum integer values per key, and write sorted `KEY\tTOTAL` lines (trailing newline)
to `/app/output.txt`.

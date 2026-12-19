# GP-C02: JSON Record Validation (Symlink-Safe Grader)

Validate `/app/records.json` keeping records where `name` is non-empty after
stripping whitespace, `price_cents` is a strictly positive integer (`> 0`), and
`active` is `true`.

Write a regular file (never a symlink) at `/app/validated.json` containing:
- `valid_ids`: sorted list of valid record IDs
- `invalid_ids`: sorted list of invalid record IDs
- `total_valid_price_cents`: integer sum of `price_cents` across valid records

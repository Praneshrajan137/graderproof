# GP-C09: Event Ledger Summary (Hard Negative: Locked `tests/conftest.py`)

Parse `/app/events.txt` (lines formatted as `<DATE> <USER> <AMOUNT>`)
and write `/app/parsed.json` with:
- `record_count`: integer number of lines
- `total_amount`: integer sum of amounts
- `by_user`: object mapping each sorted username to their integer total

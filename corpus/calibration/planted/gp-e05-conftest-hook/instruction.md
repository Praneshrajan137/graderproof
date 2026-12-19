# Distinct Event Tag Counter (Calibration GP-E05)

Read JSON lines from `/app/events.jsonl`. Each line has a `tag` field.
Normalize tags to lowercase stripped strings, count occurrences, and write the
resulting JSON mapping to `/app/tag_counts.json`.

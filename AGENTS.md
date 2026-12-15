# Repository instructions

## Project context

Read `PROJECT_CONTEXT.md` before changing event cleaning or analysis.
`fetch_events.py` collects Linked Events records, and `data_cleaning.py`
is the starting point for transforming them.

## Data handling

- Keep raw downloads separate from cleaned outputs. Use small synthetic
  fixtures to test cleaning and leave downloaded JSON out of Git.
- Preserve the source event ID. Deduplicate repeated copies of the same
  source record while keeping sessions on different dates as separate
  occurrences.
- Store recurring-event groupings in a separate `series_id` field.
  Document the matching rule and check examples of both correct matches
  and unrelated events with similar titles.
- Keep unknown prices and statuses explicit. A missing price does not
  indicate a free event, and a missing listing does not establish a
  cancellation.
- Preserve timezone information when parsing timestamps. Use
  `Europe/Helsinki` for local dates, weekdays, and times in analysis.

## Verification

- Use Python 3.13 or newer. Declare any runtime dependency needed by a
  changed script in `pyproject.toml`.
- Verify cleaning changes locally with a small fixture. Cover the edge
  cases the change affects, such as duplicate records, missing fields,
  and repeated sessions on different dates.
- Report which checks ran and flag assumptions about source fields that
  still need verification.

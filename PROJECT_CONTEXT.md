# Helsinki Events project context

## Venues/Events hotspot analysis

The project asks where English-language events in the Helsinki Linked Events
feed are scheduled. It uses two exploratory DBSCAN maps and two subdistrict
rankings to look at the same listings from different angles.

| Output | What it measures |
| --- | --- |
| Venue hotspot map | Where distinct venues in the feed cluster. Each mapped venue ID contributes one point. |
| Session hotspot map | Where scheduled occurrences cluster. A venue can contribute a point for every mapped occurrence. |
| Subdistrict rankings | Which subdistricts have the most mapped venues or sessions. Each script prints the top ten for its unit of analysis. |

[Geography preparation](prepare_geography.py) projects venue coordinates to a
metric coordinate system and uses a spatial join to assign points inside
subdistrict boundaries. The rankings group those assignments directly. DBSCAN
uses distance between points, so its clusters can cross subdistrict boundaries.

## Data coverage

The [fetch script](fetch_events.py) requests `in_language=en` for the 2026
calendar year. The hotspot scripts use the cleaned snapshot as provided.
For any finding stated as a count of **2026 starts**, check the start year in
`Europe/Helsinki`. The API results can include listings with earlier starts.

The snapshot counts include listings marked as cancelled. The maps and rankings
exclude the `helsinki:internet` location and listings missing a venue ID, name,
or coordinates.
Some listings can be mapped but have coordinates that fall within none of the
subdistrict boundaries. These listings can still contribute to a DBSCAN cluster
and are omitted from the subdistrict rankings. Report the two counts separately
in the findings.

The English-only download supports counts of English-language listings.
Measuring the share of all listings that include English would require data
across languages for the same period.

## Occurrences and series metadata

The [cleaner](data_cleaning.py) keeps the latest record per source event ID and
retains separate source IDs for separate sessions. It excludes recurring parent
records. It keeps dated umbrella listings with no child links in either
direction and retains their `super_event_type` for review.

The current maps and subdistrict rankings use venue and occurrence counts.
`series_id` is unused in those outputs. The cleaner retains it for possible
follow-up analysis, setting it from explicit source relationships and recording
how it classified each occurrence.

- `confirmed` means a direct link identifies a recurring parent, or exactly
  one recurring parent lists the occurrence when there is no direct parent link.
- `unresolved` means a direct link did not confirm a recurring parent, or
  multiple recurring parents listed the occurrence.
- `no_series_evidence` means the input provides neither kind of link. These
  records may represent standalone events or have incomplete source links.

## Optional follow-up questions

- **Variety of recurring offerings by subdistrict.** Count distinct confirmed
  series in each subdistrict. Report possible standalone events and unresolved
  links separately if adding that measure.
- **Cancellation rates by price or area.** First verify that cancelled events
  remain visible in historical API results. A missing listing leaves its
  cancellation status unknown. Compare past sessions with known prices and
  usable statuses, and account for repeated sessions from the same series.
- **Venue choice for a target attendance.** Define the attendance outcome and
  identify sources for actual attendance and venue capacity. The current
  listings can show where comparable events were scheduled.

The cleaner retains price and status fields for possible follow-up. It uses
an explicit free flag as evidence of free admission. A false flag plus a
recognizable positive amount outside a URL in the price field is evidence
of a paid offer. Blank, zero-only, or link-only prices with a false flag
leave the offer price unknown. The source price text is retained for review.

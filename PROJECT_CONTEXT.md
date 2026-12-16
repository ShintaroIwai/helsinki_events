# Helsinki Events project context

This project uses the Helsinki Linked Events API to explore where English-language events are offered in Helsinki, how cancellation rates vary, and what historical data could help an organizer choose a venue for an event of a given size.

The current [fetch script](fetch_events.py) requests events with `in_language=en` for the 2026 calendar year. The [cleaning script](data_cleaning.py) currently flattens the source records. Analyses should describe the events covered by the feed and establish how complete the location, price, and status fields are before drawing conclusions.

## Research questions

| Question | Proposed approach |
| --- | --- |
| Which areas have the highest concentration of English-language events? | Assign venues to Helsinki neighborhoods and count both scheduled sessions and distinct event series. Session counts show how often events are offered. Series counts show the variety of offerings. To measure the share of local listings that include English, collect listings across languages for the same period. |
| Which area or venue should an organizer choose for an event of X people? | Define success first. One possible definition is actual attendance of at least X people. Use venue capacity and comparable past events to build a shortlist. If enough attendance outcomes are available, explore a model that estimates the chance of reaching X using event type, price, timing, organizer, and venue. Historical listings can show where similar events were scheduled. |
| Are free events cancelled more often than paid events? | Compare cancellation rates for past sessions with known prices and usable statuses. Report the difference and its uncertainty, accounting for sessions that belong to the same series. Track unknown prices separately. Compare similar event types or organizers if the mix differs substantially between free and paid events. |
| In which areas are events less likely to be cancelled? | Compare neighborhood cancellation rates alongside sample sizes and uncertainty. If a ranking is useful, consider a model that pulls estimates for neighborhoods with few observations toward the overall rate. Differences in the mix of events and organizers can affect area-level rates. |

Check whether cancelled events remain visible in historical results before estimating either cancellation rate. If the feed drops them, periodic snapshots can preserve status changes that are visible at the time of collection. A missing listing alone does not establish that an event was cancelled.

## Recurring events

Keep one row per scheduled occurrence and attach a `series_id` where a series can be identified. A weekly event contributes multiple opportunities to attend and one offering to the diversity of its neighborhood.

The cleaner excludes recurring parents and keeps dated umbrella listings with no child links in either direction. Retained umbrella listings still have `super_event_type` set to `umbrella`, so their effect on counts can be checked if the download may have incomplete links.

The cleaner also records `series_status`. A `confirmed` occurrence has a recurring parent. An `unresolved` occurrence has a direct parent link that does not confirm recurrence, or multiple recurring parents list it. `no_series_evidence` means the input provides no direct parent link or recurring parent listing. Those occurrences are possible standalone events. A listing can also lack series links because the source data is incomplete.

1. **Deduplicate source records.** Repeated snapshots of the same source event ID should contribute one occurrence to the analysis. Keep observed status changes if snapshots are collected.
2. **Link occurrences into series.** Use explicit series relationships where available. Otherwise, start with organizer, venue, and a normalized title. Normalize case, whitespace, and clear date suffixes. Use a recurring weekday or time as supporting evidence and spot-check proposed groups, especially those with generic titles.
3. **Choose the unit for each question.** Show both occurrence and distinct series counts on the map. For cancellation risk per scheduled session, use occurrence-level rates. Also compute a rate that gives each series equal weight by averaging its cancellation rate. The difference shows how much frequent series affect the result.

## First analyses

Audit venue locations, price coverage, event status coverage, and any series relationships in the source records. Build the neighborhood counts and check whether the status data supports cancellation comparisons. Revisit venue recommendations after identifying a source of attendance and venue capacity data.

The cleaner uses an explicit free flag as evidence of free admission. A false flag plus a recognizable positive amount outside any URL in the price field is evidence of a paid offer. The offer counts as paid even if its price text mentions free admission for some groups. Blank, zero-only, or link-only prices with a false flag leave the offer price unknown. The cleaner preserves the source price text for review.

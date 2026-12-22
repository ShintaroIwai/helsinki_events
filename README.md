# Helsinki events analysis

This project explores where English-language events in the Helsinki Linked Events
feed are scheduled. It maps venue and session hotspots and ranks Helsinki
subdistricts by their counts of venues and scheduled sessions.

## Run the analysis

Use Python 3.13 or newer. From the repository root, install the dependencies with
`uv sync` and save the City of Helsinki's subdistrict boundary file as
`helsinki_osa_alueet.geojson`.

[Download the Helsinki subdistrict boundaries (GeoJSON)](https://kartta.hel.fi/ws/geoserver/avoindata/wfs?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAME=avoindata%3ASeutukartta_aluejako_helsinki_osaalue&OUTPUTFORMAT=json&SRSNAME=EPSG%3A4326)

```sh
uv run python fetch_events.py
uv run python prepare_hotspots.py
uv run python venue_hotspot_analysis.py
uv run python event_hotspot_analysis.py
```

The first two commands use the Linked Events API. They write the raw download
to `helsinki_events.json` and the enriched data to `helsinki_events_cleaned.pkl`,
respectively. If you already have the cleaned file and boundary file, run the
last two commands directly.

## Read the outputs

- **Venue hotspots** give each distinct venue in the feed one point.
- **Session hotspots** give each mapped occurrence one point. A venue that
  hosts recurring sessions can contribute many points.
- **Subdistrict rankings** list the ten subdistricts with the most venues and
  the twenty subdistricts with the most sessions in each script.
  The counts come from a spatial join with the subdistrict boundaries and
  include points outside DBSCAN clusters if they match a subdistrict.

The API request targets 2026. The current hotspot scripts use the cleaned
snapshot without a separate start-date or status filter. The maps and rankings
omit the `helsinki:internet` location and rows without the required venue
details. The rankings also omit points without a subdistrict match.

See [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) for the scope, counting rules,
and data limitations.

## License

[MIT](LICENSE)

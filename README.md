# Helsinki events analysis

<p>Using the Helsinki Linked Events API, this project
performs some data analysis.</p>

## Features

## Helsinki subdistrict boundaries

For the hotspot analysis, save the City of Helsinki's subdistrict boundary file as
`helsinki_osa_alueet.geojson` in the repository root.
[Download the Helsinki subdistrict boundaries (GeoJSON)](https://kartta.hel.fi/ws/geoserver/avoindata/wfs?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAME=avoindata%3ASeutukartta_aluejako_helsinki_osaalue&OUTPUTFORMAT=json&SRSNAME=EPSG%3A4326)

## Used Packages
- pandas
- requests
- warnings
- defaultdict (from collections)
- nullcontext (from contextlib)
- quote (from urllib.parse)
- unquote (from urllib.parse)

## Project Structure
```
src/
├── fetch_events.py    # Fetches data from API and writes it to one JSON file
├── data_cleaning.py   # Contains functions that clean the data
├── pyproject.toml     # Project metadata and dependencies
├── uv.lock            # Locked dependency versions
├── LICENSE            # Project license
├── README.md          # Project documentation
├── AGENTS.md          # Includes rules for agents
└── PROJECT_CONTEXT.md # Project context
```

## License
MIT License
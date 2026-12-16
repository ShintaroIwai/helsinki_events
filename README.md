# Helsinki events analysis

<p>Using the Helsinki Linked Events API, this project
performs some data analysis.</p>

## Features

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
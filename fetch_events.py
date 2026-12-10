import requests
import json

# API endpoint
url = "https://api.hel.fi/linkedevents/v1/event"

# parameters
# in_language - language of the event
params = {
    "in_language": "en",
    "start": "2026-12-31",
    "end": "2026-12-31"
}

event_list = []

while url:
    # request
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    # deserialize JSON
    data = response.json()

    event_list.extend(data.get("data", []))
    url = data.get("meta", {}).get("next")
    params=None

with open("helsinki_events_test.json", "w", encoding="utf-8") as file:
    json.dump(event_list, file, ensure_ascii=False, indent=2)

print(f"Downloaded {len(event_list)} events")


import json
import pandas as pd

def load_events(file_name):
    with open(file_name, "r", encoding="utf-8") as file:
        return json.load(file)

def clean_events(raw_events):
    converted = pd.json_normalize(raw_events)



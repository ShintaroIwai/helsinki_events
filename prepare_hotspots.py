import pandas as pd
from data_cleaning import clean_events, load_events

raw_events = load_events("helsinki_events.json")
events = clean_events(raw_events, enrich=True)

events.to_pickle("helsinki_events_cleaned.pkl")
import pandas as pd
import geopandas as gpd

# read the pickle file
events = pd.read_pickle("helsinki_events_cleaned.pkl")

# read the geojson file
neighborhoods = gpd.read_file("helsinki_osa_alueet.geojson")

# columns we want to keep for this analysis
venue_coordinates = ["venue_id", "venue_latitude", "venue_longitude"]

# print(events[[venue_coordinates]].head())
# print(events.columns.to_list())

# prepare for DBSCAN and drop every column but venue_id, venue_latitude, and venue_longitude
# also remove duplicate venue_id:s since we want to count a venue only once
venues = events[venue_coordinates].dropna().drop_duplicates(subset="venue_id")

# make a geoDataFrame so from venues so that we can match venues to neighborhoods
venue_gdf = gpd.GeoDataFrame(
    venues,
    geometry=gpd.points_from_xy(venues["venue_longitude"], venues["venue_latitude"]),
    crs="EPSG:4326")

print(neighborhoods[["id","nimi","geometry"]].head())
print(neighborhoods.columns.to_list())
print(venue_gdf.head())
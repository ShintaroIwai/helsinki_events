import pandas as pd
import geopandas as gpd
import numpy as np
from sklearn.cluster import DBSCAN
import matplotlib.pyplot as plt

# read the pickle file
events = pd.read_pickle("helsinki_events_cleaned.pkl")

# read the geojson file
raw_neighborhoods = gpd.read_file("helsinki_osa_alueet.geojson")

# columns we want to keep for this analysis
venue_coordinates = ["venue_id", "venue_name", "venue_latitude", "venue_longitude"]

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


neighborhoods = raw_neighborhoods[["id", "nimi", "geometry"]]

# joins the two geopandas dataframes so that each venue has a neighborhood associated with it
venue_neighborhoods = venue_gdf.sjoin(neighborhoods, how="left", predicate="within")

venue_neighborhoods = venue_neighborhoods[["venue_id", "nimi"]]
venue_neighborhoods = venue_neighborhoods.rename(columns={"nimi": "neighborhood"})

# new_venues = venues.join(venue_neighborhoods, on="venue_id", how="left")
#
# print(new_venues.head())

# Where are the venues that host English-speaking events concentrated? (all venues weighted equally)
reprojected_coordinates = venue_gdf.to_crs(crs="EPSG:3067")

# print(reprojected_coordinates.columns.to_list())

# visualization of venues
ax = reprojected_coordinates.plot(figsize=(8, 8), markersize=4)
ax.set_axis_off()
plt.show()


X = np.column_stack((reprojected_coordinates.geometry.x, reprojected_coordinates.geometry.y))


# venue concentration
venue_concentration = DBSCAN(eps=1000, min_samples=5).fit_predict(X)

print(venue_concentration)
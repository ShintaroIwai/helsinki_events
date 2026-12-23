import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd


MAP_CRS = "EPSG:3067"


def prepare_geography(events, raw_neighborhoods, remove_venue_duplicates=True):
    """Return projected venue points with neighborhood assignments and boundaries."""
    venue_columns = ["venue_id", "venue_name", "venue_latitude", "venue_longitude"]
    venue_rows = events.loc[events["venue_id"] != "helsinki:internet", venue_columns].dropna()

    if remove_venue_duplicates:
        venue_rows = venue_rows.drop_duplicates(subset="venue_id")

    venues = gpd.GeoDataFrame(
        venue_rows,
        geometry=gpd.points_from_xy(
            venue_rows["venue_longitude"], venue_rows["venue_latitude"]
        ),
        crs="EPSG:4326",
    ).to_crs(MAP_CRS)

    neighborhoods = (
        raw_neighborhoods[["id", "nimi", "geometry"]]
        .rename(columns={"id": "neighborhood_id", "nimi": "neighborhood"})
        .to_crs(MAP_CRS)
    )
    venues = venues.sjoin(neighborhoods, how="left", predicate="within")
    return (
        venues[[*venue_columns, "geometry", "neighborhood_id", "neighborhood"]],
        neighborhoods,
    )

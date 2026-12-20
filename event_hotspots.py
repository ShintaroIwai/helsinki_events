import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd


MAP_CRS = "EPSG:3067"


def prepare_geography(events, raw_neighborhoods, remove_venue_duplicates=True):
    """Return projected venue points with neighborhood assignments and boundaries."""
    venue_columns = ["venue_id", "venue_name", "venue_latitude", "venue_longitude"]
    venue_rows = events[venue_columns].dropna()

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


def plot_venue_concentration(venues):
    """Plot each venue as an equally sized point."""
    ax = venues.plot(figsize=(8, 8), markersize=4)
    ax.set_axis_off()
    return ax


def main():
    events = pd.read_pickle("helsinki_events_cleaned.pkl")
    raw_neighborhoods = gpd.read_file("helsinki_osa_alueet.geojson")
    venues, neighborhoods = prepare_geography(events, raw_neighborhoods)
    print(venues.columns.to_list())
    # plot_venue_concentration(venues)
    # plt.show()


if __name__ == "__main__":
    main()

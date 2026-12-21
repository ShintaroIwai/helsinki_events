from prepare_geography import prepare_geography
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from sklearn.cluster import DBSCAN
from sklearn.neighbors import NearestNeighbors
import numpy as np
from sklearn.metrics import silhouette_score
from venue_hotspot_analysis import (plot_k_distances,
                                    plot_venue_concentration as plot_event_concentration)

def main():
    raw_events = pd.read_pickle("helsinki_events_cleaned.pkl")
    raw_neighborhoods = gpd.read_file("helsinki_osa_alueet.geojson")
    events, neighborhoods = prepare_geography(raw_events, raw_neighborhoods, remove_venue_duplicates=False)
    X = np.column_stack([events.geometry.x, events.geometry.y])

    # print(events["venue_name"].value_counts().head(50))
    #
    # plot_k_distances(X, min_samples=10)
    # plt.show()

    # compared to the venue analysis, a smaller epsilon makes sense since more events could
    # be concentrated in one spot, but the min_samples should be larger since there are
    # single venues that can form a cluster on its own if there are enough events

    db = DBSCAN(eps=200, min_samples=25).fit(X)
    events["cluster"] = db.labels_
    print(events["cluster"].value_counts())

    clustered = db.labels_ != -1
    clustered_labels = db.labels_[clustered]
    if 2 <= len(np.unique(clustered_labels)) < len(clustered_labels):
        score = silhouette_score(X[clustered], clustered_labels)
        print(f"Silhouette excluding noise: {score:.3f}")

if __name__ == "__main__":
    main()
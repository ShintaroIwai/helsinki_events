from prepare_geography import prepare_geography
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from sklearn.cluster import DBSCAN
from sklearn.neighbors import NearestNeighbors
import numpy as np
from sklearn.metrics import silhouette_score

# finding where the elbow is when doing k nearest neighbors - use this to set the right distance for DBSCAN
def plot_k_distances(X, min_samples):
    neighbors = NearestNeighbors(n_neighbors=min_samples).fit(X)
    distances, indices = neighbors.kneighbors(X)
    k_distances = sorted(distances[:, -1])

    fig, ax = plt.subplots()
    ax.plot(k_distances)
    ax.set_xlabel("Venues sorted by neighbor distance")
    ax.set_ylabel("Distance to kth neighbor (m)")
    ax.set_title(f"min_samples = {min_samples}")
    return ax

def plot_venue_concentration(venues):
    """Plot each venue as an equally sized point."""
    ax = venues.plot(figsize=(8, 8), markersize=4)
    ax.set_axis_off()
    return ax


def plot_venue_clusters(venues, neighborhoods, X, core, venue_area_labels=False):
    """Draw the cluster map and return its axes."""
    labels = venues["cluster"].to_numpy()
    noise = labels == -1
    cluster_ids = np.unique(labels[~noise])

    fig, ax = plt.subplots(figsize=(9, 9))
    neighborhoods.boundary.plot(ax=ax, color="lightgray", linewidth=0.5)

    if noise.any():
        ax.scatter(
            X[noise, 0], X[noise, 1],
            color="gray", marker="x", s=14, label="Noise",
        )

    colors = plt.get_cmap("tab20", max(1, len(cluster_ids)))
    for index, cluster_id in enumerate(cluster_ids):
        members = labels == cluster_id
        core_points = X[members & core]
        border_points = X[members & ~core]
        color = colors(index)

        ax.scatter(
            core_points[:, 0], core_points[:, 1],
            color=color, marker="o", s=18, label=f"Cluster {cluster_id}",
        )
        ax.scatter(
            border_points[:, 0], border_points[:, 1],
            color=color, marker="x", s=24,
        )

    if venue_area_labels:
        # Anchor area labels to clustered venues in the named subdistricts.
        area_labels = [
            ("City centre", ("Kamppi", "Kluuvi"), (100, 0)),
            ("Kallio–Vallila–Kalasatama", ("Linjat", "Vallila", "Kalasatama"), (150, 28)),
            ("Ruoholahti–Jätkäsaari", ("Ruoholahti", "Jätkäsaari"), (-42, -30)),
            ("Suomenlinna", ("Suomenlinna",), (45, -18)),
        ]
        for label, subdistricts, offset in area_labels:
            area = ~noise & venues["neighborhood"].isin(subdistricts).to_numpy()
            if area.any():
                ax.annotate(
                    label,
                    xy=X[area].mean(axis=0),
                    xytext=offset,
                    textcoords="offset points",
                    ha="right" if offset[0] < 0 else "left",
                    va="center",
                    fontsize=9,
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 2},
                    arrowprops={"arrowstyle": "-", "color": "0.35", "linewidth": 0.8},
                )

    ax.set_title(f"Helsinki venue clusters · {len(cluster_ids)} clusters")
    ax.set_aspect("equal")
    ax.set_axis_off()
    ax.legend(loc="upper right")
    return ax


def main():
    events = pd.read_pickle("helsinki_events_cleaned.pkl")
    raw_neighborhoods = gpd.read_file("helsinki_osa_alueet.geojson")
    venues, neighborhoods = prepare_geography(events, raw_neighborhoods)
    print(venues["venue_name"].count())
    X = np.column_stack([venues.geometry.x, venues.geometry.y])

    # test different min_sample values
    # plot_k_distances(X, min_samples=4)
    # plt.show()

    db = DBSCAN(eps=500, min_samples=11).fit(X)
    venues["cluster"] = db.labels_
    print(venues["cluster"].value_counts())

    clustered = db.labels_ != -1
    clustered_labels = db.labels_[clustered]
    if 2 <= len(np.unique(clustered_labels)) < len(clustered_labels):
        score = silhouette_score(X[clustered], clustered_labels)
        print(f"Silhouette excluding noise: {score:.3f}")

    # by neighborhood
    print(venues.groupby("neighborhood").size().sort_values(ascending=False).head(10))

    core = np.zeros(len(db.labels_), dtype=bool)
    core[db.core_sample_indices_] = True
    plot_venue_clusters(venues, neighborhoods, X, core, True)
    plt.savefig("venue-hotspots.png", bbox_inches="tight")
    plt.show()

if __name__ == "__main__":
    main()

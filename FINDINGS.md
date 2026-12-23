## Summary

The analysis uses a Helsinki Linked Events snapshot requested for 2026. The counts
cover English-language listings associated with physical venues, including
listings marked as cancelled. Kamppi has the most distinct venues (30), and
Itäkeskus has the most session listings (531).

In terms of venue hotspots, DBSCAN identified four primary clusters with the chosen parameters
(with Kamppi being grouped in the "city centre" group). Two of the four clusters covered
a large area geographically (city centre and the Kallio- Vallila-Kalasatama clusters),
indicating a continuous spread of event venues that host English-language
events in those areas.

Many session clusters overlap the four venue hotspots. Others appear outside
central Helsinki, including in Malmi and Itäkeskus. In several northern and
eastern subdistricts, one venue accounts for most of the listings. Itäkeskus
Library accounts for 475 of 531 listings in Itäkeskus, Myllypuro Library for
158 of 161 in Myllypuro, and Community House Lassila for 139 of 145 in Lassila.

## Results

The epsilon for DBSCAN was chosen through looking at the k-distance graph, identifying a few potential
epsilon values, and testing them with different min_sample values. In addition, the silhouette score
was used to compare model performance when using different parameters. The epsilon and min_samples in the
event session cluster analysis is lower and higher respectively to account for many event sessions
happening at the same venue (0 distance between multiple event sessions). For some highly-used venues,
one venue forms a cluster in the event session cluster analysis.

### DBSCAN cluster analysis
Venue hotspot clusters (eps=500m, min_samples=11)
![Map of clusters of venues that host English-language events, one point per venue](venue-hotspots.png)

#### Venue cluster sensitivity to radius

DBSCAN was rerun on the same 315 venues at three radii, with
`min_samples=11` held fixed.

| Radius (m) | Clusters | Venues in clusters | Venues labeled noise |
|-----------:|---------:|-------------------:|---------------------:|
| 400        |        2 |                116 |                  199 |
| 500        |        4 |                172 |                  143 |
| 600        |        3 |                186 |                  129 |

More venues joined clusters as the radius increased, while the cluster count
rose from two to four and then fell to three. The four clusters shown above
are specific to the 500 m setting among the three radii tested.

#### Session clusters

Event hotspot clusters (eps=200m, min_samples=26)
![Map of clusters of English-language events in Helsinki, one point per event instance](event-hotspots.png)

Of the 4,241 mapped listings, 35 were marked cancelled and 9 started before 2026 in Helsinki local time. The subdistrict rankings exclude 260 mapped listings with no subdistrict match.

#### Session cluster sensitivity to radius

DBSCAN was rerun on the same 4,241 mapped session listings at three radii, with
`min_samples=26` held fixed.

| Radius (m) | Clusters | Sessions in clusters | Sessions labeled noise |
|-----------:|---------:|---------------------:|-----------------------:|
| 160        |       36 |                3,352 |                    889 |
| 200        |       37 |                3,558 |                    683 |
| 240        |       37 |                3,674 |                    567 |

The cluster count stayed between 36 and 37 across the tested radii. From
200 m to 240 m, the count stayed at 37 while 116 more sessions were assigned
to clusters overall. Two clusters with 565 and 79 sessions at 200 m merged
at 240 m. A separate cluster formed entirely from sessions labeled noise
at 200 m.

### Top 10 subdistricts by venues with English-language listings
| Neighborhood    | Number of venues |
|-----------------|-----------------:|
| Kamppi          |               30 |
| Kluuvi          |               23 |
| Suomenlinna     |               14 |
| Kruununhaka     |               12 |
| Kalasatama      |               11 |
| Vallila         |               10 |
| Taka-Töölö      |                9 |
| Ruoholahti      |                9 |
| Ullanlinna      |                9 |
| Kaartinkaupunki |                9 |

### Top 20 subdistricts by English-language session listings
| Neighborhood   | Session listings |
|----------------|--------------------:|
| Itäkeskus      |                 531 |
| Kluuvi         |                 406 |
| Kamppi         |                 394 |
| Suomenlinna    |                 265 |
| Kontula        |                 196 |
| Myllypuro      |                 161 |
| Lassila        |                 145 |
| Itä-Pasila     |                 112 |
| Vallila        |                 104 |
| Harju          |                 103 |
| Linjat         |                  89 |
| Keski-Vuosaari |                  88 |
| Pihlajamäki |                  85 |
| Katajanokka |                  83 |
| Etu-Töölö |                  77 |
| Ruoholahti |                  76 |
| Kannelmäki |                  74 |
| Punavuori |                  72 |
| Käpylä |                  66 |
| Taka-Töölö |                  56 |

### Top 20 venues by English-language session listings
| Venue name                    | Session listings |
|-------------------------------| ---: |
| Itäkeskus Library             | 475 |
| Helsinki Central Library Oodi | 294 |
| Myllypuro Library             | 158 |
| Community House Lassila | 139 |
| Suomenlinna Museum | 128 |
| GTC Café | 120 |
| Pasila Library | 107 |
| Myyrmäki Library | 97 |
| Teerenpeli Kamppi | 89 |
| Playground Kiikku | 88 |
| Vuosaari Library | 85 |
| Community house Alppila | 76 |
| Kannelmäki Library | 74 |
| Martinlaakso Library | 65 |
| Community house Kontula | 65 |
| Playground Kimmo | 64 |
| Playground Linja | 62 |
| NoName Theatre | 57 |
| Eurohostel | 54 |
| Studio & Bar Helsinki | 50 |

## Limitations/Notes

- The maps and rankings exclude 62 listings assigned to the `helsinki:internet` location and 9 listings with missing venue details.
- The session map includes 4,241 listings. Of those, 35 were marked as cancelled and 9 had Helsinki-local start dates before 2026.
- The subdistrict rankings omit 17 mapped venues and 260 mapped sessions without a subdistrict match. Across those 260 sessions, DBSCAN assigned 189 to clusters and labeled 71 as noise. All 17 unmatched venues were noise in the venue analysis.
- Recurring events contribute one listing per session. A series with many sessions can have more influence on the map than a standalone event.

## Snapshot provenance

The [fetch script](fetch_events.py) requests Linked Events with
`in_language=en`, `start=2026-01-01`, and `end=2026-12-31`.
The local raw snapshot has 4,667 records, and the enriched snapshot used
for the maps has 4,312 occurrence rows. The
[Helsinki subdistrict boundaries](README.md#run-the-analysis) contain 148
features.

The raw snapshot, enriched snapshot, and boundary file were last modified
locally on December 11, 16, and 16, 2026, respectively. These dates come from
file metadata. Exact API request times are unknown.

SHA-256 checksums for the local inputs

```text
04cd4636dd60c393dc8964a04de664186750153769eb34a289b1c03a60db2046  helsinki_events.json
4d9bce0e3c18499bbfd8b60330a952d7194fa91a07bd45b44216b5672d366967  helsinki_events_cleaned.pkl
b545ef245b2784c2432e6cc7700a7e0811d99dead29e2f2d447b192fd8255377  helsinki_osa_alueet.geojson
```

## Summary

The event data included here are a snapshot requested for the year 2026 from the Helsinki Linked Events API.
In terms of distinct venues, the Kamppi district has the most venues that host English-language
events with 30 venues. In terms of event sessions, Itäkeskus had the highest number of event sessions
with 531 sessions.

In terms of venue hotspots, DBSCAN identified four primary clusters with the chosen parameters
(with Kamppi being grouped in the "city centre" group). Two of the four clusters covered
a large area geographically (city centre and the Kallio- Vallila-Kalasatama clusters),
indicating a continuous spread of event venues that host English-language
events in those areas.

The event session hotspots show similar trends, with many clusters located where the four venue hotspots
are. However, a handful of clusters that are outside central Helsinki (Malmi, Itäkeskus etc.). This shows
that while there might not be many venues outside of central Helsinki that host English-language events,
some neighborhoods in northern and eastern Helsinki have a specific venue/a few specific venues that act
as a hub for English-language events. For instance, 531 English-language events happened in Itäkeskus,
475 of which were hosted at Itäkeskus Library. Similarly, 158 of 161 English-language events in Myllypuro
were in one venue, the Myllypuro Library. Likewise, 139 out of 145 English-language events in Lassila was
at Community House Lassila.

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

Event hotspot clusters (eps=200m, min_samples=26)
![Map of clusters of English-language events in Helsinki, one point per event instance](event-hotspots.png)

### Subdistrict analysis - Top 10 districts with English-event-hosting venues
| Neighborhood    | Number of venues |
|-----------------|-----------------:|
| Kamppi          |               30 |
| Kluuvi          |               24 |
| Suomenlinna     |               14 |
| Kruununhaka     |               12 |
| Kalasatama      |               11 |
| Vallila         |               10 |
| Taka-Töölö      |                9 |
| Ruoholahti      |                9 |
| Ullanlinna      |                9 |
| Kaartinkaupunki |                9 |

### Subdistrict analysis - Top 20 districts with English-language events
| Neighborhood   | Event session count |
|----------------|--------------------:|
| Itäkeskus      |                 531 |
| Kluuvi         |                 468 |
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

### Top 20 venues with the most English-language event sessions hosted
| Venue name                    | Event session count |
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
| Internet | 62 |
| NoName Theatre | 57 |
| Eurohostel | 54 |

## Limitations/Notes

- There were 7 venues (accounting for 9 events) that were missing coordinates. They were dropped for this analysis.
- 17 venues (accounting for 260 events) did not have a subdistrict match. They were excluded from the subdistrict rankings.
They are, however, present in the DBSCAN clusters.
- Even if an event is regularly occurring event, each session is counted as a separate event, thus
giving more weight to a regular series of a single event series over standalone events.

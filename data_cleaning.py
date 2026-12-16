import json
import re
import warnings
from collections import defaultdict
from contextlib import nullcontext
from urllib.parse import quote, unquote

import pandas as pd
import requests


LINKED_EVENTS_URL = "https://api.hel.fi/linkedevents/v1"
PRICE_AMOUNT = r"[0-9]+(?:[.,][0-9]+)?"
PRICE_AMOUNTS = rf"{PRICE_AMOUNT}(?:\s*[-–/]\s*{PRICE_AMOUNT})*"
EURO_AMOUNT = re.compile(
    rf"(?<![\w.,+\-])({PRICE_AMOUNTS})\s*(?:€|(?:eur|euros?|euroa|e)\b)"
    rf"|(?:€|\beur\s+)\s*({PRICE_AMOUNTS})",
    re.IGNORECASE,
)
BARE_PRICE = re.compile(rf"({PRICE_AMOUNTS})(?:\s*/\s*(?:person|pax|hlö))?", re.IGNORECASE)
PRICE_URL = re.compile(r"""(?<![\w/])(?:(?:https?:)?//|www\.)[^\s<>"']+""", re.IGNORECASE)

SOURCE_COLUMNS = [
    "id",
    "name",
    "start_time",
    "end_time",
    "location",
    "in_language",
    "super_event",
    "super_event_type",
    "sub_events",
    "event_status",
    "last_modified_time",
    "deleted",
    "offers",
    "provider",
    "publisher",
    "keywords",
    "maximum_attendee_capacity",
]


def load_events(file_name):
    """Read the downloaded JSON file into a list of event records."""
    with open(file_name, "r", encoding="utf-8") as file:
        return json.load(file)


def _reference_id(reference):
    """Extract an ID from a Linked Events reference."""
    if isinstance(reference, dict):
        reference = reference.get("@id")
    if isinstance(reference, str):
        # unquote decodes URL escapes such as %3A to : so IDs can be compared.
        return unquote(reference.rstrip("/").rsplit("/", 1)[-1]) or None
    return None


def _reference_ids(references):
    """Extract IDs from a list of references, skipping missing IDs."""
    if not isinstance(references, list):
        return []
    return [
        reference_id
        for reference in references
        if (reference_id := _reference_id(reference))
    ]


def _clean_offers(offers):
    """Keep the original free flag and price text for each offer."""
    if not isinstance(offers, list):
        return []
    return [{"is_free": offer.get("is_free"), "price": offer.get("price")} for offer in offers]


def _has_positive_price(price):
    """Look for a positive amount outside links in a localized price field."""
    texts = price.values() if isinstance(price, dict) else (price,)
    for text in texts:
        if not isinstance(text, str):
            continue
        text = PRICE_URL.sub(" ", text)
        bare = BARE_PRICE.fullmatch(text.strip())
        amounts = [bare[1]] if bare else [
            before or after for before, after in EURO_AMOUNT.findall(text)
        ]
        if any(digit in amount for amount in amounts for digit in "123456789"):
            return True
    return False


def _price_type(offers):
    """Summarize an event's offers as free, paid, mixed, or unknown."""
    types = set()
    for offer in offers:
        if offer["is_free"] is True:
            types.add("free")
        elif offer["is_free"] is False and _has_positive_price(offer["price"]):
            types.add("paid")
        else:
            types.add("unknown")
    if types == {"free"}:
        return "free"
    if types == {"paid"}:
        return "paid"
    if {"free", "paid"} <= types:
        return "mixed"
    return "unknown"


def _series_details(events, occurrences, session):
    """Return each occurrence's confirmed series ID and matching status."""
    recurring = events.loc[events["super_event_type"].eq("recurring") & events["id"].notna()]
    recurring_ids = set(recurring["id"])
    # Enrichment can confirm a direct link whose parent is outside the download.
    if session is not None:
        known_ids = set(events["id"].dropna())
        for parent_id in occurrences["super_event_id"].dropna().unique():
            if parent_id not in known_ids:
                parent = _fetch_resource(session, "event", parent_id)
                if parent.get("super_event_type") == "recurring":
                    recurring_ids.add(parent_id)

    # Reverse sub_events into a lookup from child ID to recurring parent IDs.
    parents_by_child = defaultdict(set)
    for parent_id, sub_events in recurring[["id", "sub_events"]].itertuples(index=False, name=None):
        for child_id in _reference_ids(sub_events):
            parents_by_child[child_id].add(parent_id)

    details = []
    child_links = occurrences[["id", "super_event_id"]]
    for event_id, parent_id in child_links.itertuples(index=False, name=None):
        # A direct super_event link takes precedence over parent-side listings.
        if pd.notna(parent_id):
            if parent_id in recurring_ids:
                details.append((parent_id, "confirmed"))
            else:
                details.append((None, "unresolved"))
            continue

        # Use the parent-side listing only when it identifies a single series.
        candidates = parents_by_child.get(event_id, set())
        if len(candidates) == 1:
            details.append((next(iter(candidates)), "confirmed"))
        elif candidates:
            details.append((None, "unresolved"))
        else:
            details.append((None, "no_series_evidence"))

    return pd.DataFrame(
        details, index=occurrences.index, columns=["series_id", "series_status"], dtype="string"
    )


def _fetch_resource(session, resource_type, resource_id):
    """Fetch one Linked Events record, warning when a lookup fails."""
    encoded_id = quote(resource_id, safe=":")
    try:
        response = session.get(f"{LINKED_EVENTS_URL}/{resource_type}/{encoded_id}/", timeout=15)
        if response.status_code in (404, 410):
            return {}
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        warnings.warn(
            f"Linked Events {resource_type} lookup for {resource_id} failed: {error}",
            RuntimeWarning,
            stacklevel=2,
        )
        return {}


def _display_name(resource):
    """Prefer the English name, then Finnish or Swedish."""
    names = resource.get("name") or {}
    return names.get("en") or names.get("fi") or names.get("sv") or None


def _venue_details(place):
    """Return a display name and longitude and latitude from a GeoJSON point."""
    position = place.get("position") or {}
    coordinates = position.get("coordinates") or []
    longitude, latitude = None, None
    if position.get("type") == "Point" and len(coordinates) >= 2:
        longitude, latitude = coordinates[:2]
    return _display_name(place), longitude, latitude


def _add_resource_details(events, session):
    """Add resource details using one lookup per distinct ID in this DataFrame."""
    venues = {}
    labels = {}
    if session is not None:
        for venue_id in events["venue_id"].dropna().unique():
            venues[venue_id] = _venue_details(_fetch_resource(session, "place", venue_id))
        for keyword_id in events["keyword_ids"].explode().dropna().unique():
            labels[keyword_id] = _display_name(_fetch_resource(session, "keyword", keyword_id))

    # Reuse the lookup dictionaries to fill in details for each event row.
    details = pd.DataFrame(
        [venues.get(venue_id, (None, None, None)) for venue_id in events["venue_id"]],
        index=events.index,
        columns=["venue_name", "venue_longitude", "venue_latitude"],
    )
    events["venue_name"] = details["venue_name"].astype("string")
    events["venue_longitude"] = pd.to_numeric(details["venue_longitude"]).astype("Float64")
    events["venue_latitude"] = pd.to_numeric(details["venue_latitude"]).astype("Float64")
    # Keep labels in the same order as keyword_ids, including missing labels.
    events["keyword_labels"] = events["keyword_ids"].map(
        lambda ids: [labels.get(keyword_id) for keyword_id in ids]
    )


def clean_events(raw_events: list[dict], *, enrich: bool = False) -> pd.DataFrame:
    """Turn raw events into a DataFrame with one row per occurrence.

    Keep the latest record per source ID and use Helsinki time for start and
    end. Keep occurrences with missing analysis fields so each analysis can
    select the rows it needs.

    Exclude recurring parents. Keep umbrella listings with a start time and
    no child links in either direction. The super_event_type field identifies
    retained umbrella listings when checking coverage.

    The series_status field explains how each occurrence was classified.

    - confirmed means either the direct parent is marked recurring or, when
      there is no direct link, exactly one recurring parent lists the event
      in sub_events. The parent's source ID becomes the series_id.
    - unresolved means the direct link did not confirm a recurring parent,
      or multiple recurring parents listed the event. The series_id is missing.
    - no_series_evidence means the cleaner found neither a direct link nor
      a recurring parent's listing. These are possible standalone events.
      Incomplete source links can also produce this status.

    Count occurrence rows to measure how often events are offered. Count
    distinct series_id values to count confirmed recurring series. Matching
    uses source links regardless of title similarity.

    Cleaning is offline by default. Set enrich=True to look up missing parent
    records, venue details, and keyword labels. Failed lookups leave their
    corresponding fields missing.
    """
    events = pd.DataFrame.from_records(raw_events, columns=SOURCE_COLUMNS)
    # Keep the latest version per source ID, using input order for equal timestamps.
    events["last_modified_time"] = pd.to_datetime(
        events["last_modified_time"], format="ISO8601", utc=True
    )
    events = events.sort_values("last_modified_time", kind="stable", na_position="first")
    duplicates = events["id"].notna() & events["id"].duplicated(keep="last")
    events = events.loc[~duplicates].sort_index().copy()

    events["super_event_id"] = events["super_event"].map(_reference_id)
    # Keep parent records available for matching while returning occurrence rows.
    has_children = events["sub_events"].map(_reference_ids).map(bool) | events["id"].isin(
        events["super_event_id"].dropna()
    )
    umbrella_container = events["super_event_type"].eq("umbrella") & (
        has_children | events["start_time"].isna()
    )
    parent_rows = events["super_event_type"].eq("recurring") | umbrella_container
    occurrences = events.loc[~parent_rows].copy()
    for column in ("start_time", "end_time"):
        timestamps = pd.to_datetime(occurrences[column], format="ISO8601", utc=True)
        occurrences[column] = timestamps.dt.tz_convert("Europe/Helsinki")

    session_context = requests.Session() if enrich and not occurrences.empty else nullcontext()
    with session_context as session:
        series = _series_details(events, occurrences, session)
        occurrences[["series_id", "series_status"]] = series
        occurrences["venue_id"] = occurrences["location"].map(_reference_id)
        occurrences["language_codes"] = occurrences["in_language"].map(_reference_ids)
        occurrences["has_english"] = occurrences["language_codes"].map(lambda codes: "en" in codes)
        occurrences["keyword_ids"] = occurrences["keywords"].map(_reference_ids)
        occurrences["offers"] = occurrences["offers"].map(_clean_offers)
        occurrences["price_type"] = occurrences["offers"].map(_price_type)
        occurrences["maximum_attendee_capacity"] = occurrences["maximum_attendee_capacity"].astype(
            "Int64"
        )
        occurrences["deleted"] = occurrences["deleted"].astype("boolean")
        _add_resource_details(occurrences, session)

    return occurrences.drop(
        columns=["location", "in_language", "keywords", "super_event", "sub_events"]
    ).reset_index(drop=True)


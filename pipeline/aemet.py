"""Incremental, bounded AEMET ingestion. Credentials are never logged."""
import os
from datetime import date, timedelta
from urllib.parse import urlparse
import httpx
from .observations import normalize

BASE = "https://opendata.aemet.es/opendata/api"

def ranges(start, end):
    if start > end:
        raise ValueError("Start after end")
    while start <= end:
        stop = min(end, start + timedelta(days=27))
        yield start, stop
        start = stop + timedelta(days=1)

def fetch(client, station, start, end, key):
    if not station.isalnum():
        raise ValueError("Invalid station")
    url = f"{BASE}/valores/climatologicos/diarios/datos/fechaini/{start}T00:00:00UTC/fechafin/{end}T23:59:59UTC/estacion/{station}"
    try:
        response = client.get(url, params={"api_key": key}, follow_redirects=False)
        response.raise_for_status()
        meta = response.json()
        if str(meta.get("estado")) == "404":
            return []
        target = urlparse(meta["datos"])
        if target.scheme != "https" or target.hostname != "opendata.aemet.es" or target.username or target.password or target.port not in (None, 443):
            raise ValueError("Unexpected data URL")
        data = client.get(target.geturl(), follow_redirects=False)
        data.raise_for_status()
        rows = data.json()
        if not isinstance(rows, list):
            raise ValueError("Invalid response")
        normalized = [normalize(row) for row in rows]
        if any(r["station"] != station or not start.isoformat() <= r["day"] <= end.isoformat() for r in normalized):
            raise ValueError("Unexpected station or date")
        return normalized
    except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError) as exc:
        raise RuntimeError("AEMET request or validation failed") from None

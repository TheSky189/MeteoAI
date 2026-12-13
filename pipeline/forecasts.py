"""Archive daily numerical forecasts as retrieved, never infer issue time."""
import json
from datetime import datetime, timezone, date
from math import isfinite
import httpx

URL = "https://api.open-meteo.com/v1/forecast"
VARIABLES = ("temperature_2m_max","temperature_2m_min","precipitation_sum","precipitation_probability_max")

def parse_daily(payload, station, retrieved_at):
    if retrieved_at.utcoffset() is None:
        raise ValueError("Timezone-aware retrieval required")
    daily = payload["daily"]
    days = daily["time"]
    if len(set(days)) != len(days) or any(len(daily[k]) != len(days) for k in VARIABLES):
        raise ValueError("Invalid daily series")
    result = []
    for i, day in enumerate(days):
        date.fromisoformat(day)
        values = [daily[k][i] for k in VARIABLES]
        if any(v is not None and (not isinstance(v,(int,float)) or not isfinite(v)) for v in values):
            raise ValueError("Invalid forecast value")
        hi, lo, rain, prob = values
        if (hi is not None and lo is not None and hi < lo) or (rain is not None and rain < 0) or (prob is not None and not 0 <= prob <= 100):
            raise ValueError("Invalid forecast bounds")
        result.append(dict(station=station, valid_day=day, retrieved_at=retrieved_at.astimezone(timezone.utc).isoformat(),
                           timezone=payload["timezone"], source="Open-Meteo", model="provider_default",
                           temp_max=hi,temp_min=lo,precipitation=rain,rain_probability=None if prob is None else prob/100))
    return result

def capture(client, station, latitude, longitude, days=8):
    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180 or not 1 <= days <= 14:
        raise ValueError("Invalid location or horizon")
    response = client.get(URL, params={"latitude":latitude,"longitude":longitude,"forecast_days":days,
        "daily":",".join(VARIABLES),"timezone":"auto","temperature_unit":"celsius","precipitation_unit":"mm"})
    response.raise_for_status()
    return parse_daily(response.json(), station, datetime.now(timezone.utc))

def save_forecasts(conn, rows):
    conn.execute("""CREATE TABLE IF NOT EXISTS forecast_snapshots (
        station TEXT NOT NULL, valid_day TEXT NOT NULL, retrieved_at TEXT NOT NULL,
        timezone TEXT NOT NULL, source TEXT NOT NULL, model TEXT NOT NULL,
        temp_max REAL,temp_min REAL,precipitation REAL,rain_probability REAL,
        PRIMARY KEY(station,valid_day,retrieved_at,source,model))""")
    keys=("station","valid_day","retrieved_at","timezone","source","model","temp_max","temp_min","precipitation","rain_probability")
    with conn:
        conn.executemany("INSERT OR IGNORE INTO forecast_snapshots VALUES (?,?,?,?,?,?,?,?,?,?)",
                         [tuple(row[k] for k in keys) for row in rows])

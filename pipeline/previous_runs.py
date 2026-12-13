"""Fixed-lead hourly historical forecasts, distinct from actual run timestamps."""
from datetime import datetime, timezone, date
from math import isfinite
import json

URL="https://previous-runs-api.open-meteo.com/v1/forecast"
VARIABLES=("temperature_2m","precipitation")

def parse(payload, station, model, leads):
    hourly=payload["hourly"]
    times=hourly["time"]
    if len(set(times))!=len(times):
        raise ValueError("Duplicate timestamps")
    result=[]
    for lead in leads:
        series=[hourly[f"{v}_previous_day{lead}"] for v in VARIABLES]
        if any(len(s)!=len(times) for s in series):
            raise ValueError("Invalid series length")
        for t,temp,rain in zip(times,*series):
            valid=datetime.fromisoformat(t)
            if valid.utcoffset() is not None and valid.utcoffset().total_seconds()!=0:
                raise ValueError("Expected UTC timestamp")
            valid=valid.replace(tzinfo=timezone.utc)
            if any(v is not None and (not isinstance(v,(int,float)) or not isfinite(v)) for v in (temp,rain)):
                raise ValueError("Invalid value")
            if rain is not None and rain<0:
                raise ValueError("Negative precipitation")
            result.append((station,model,valid.isoformat(),lead,temp,rain))
    return result

def download(client,station,latitude,longitude,start,end,model="gfs_seamless",leads=tuple(range(1,8))):
    if not -90<=latitude<=90 or not -180<=longitude<=180 or not leads or any(x not in range(1,8) for x in leads):
        raise ValueError("Invalid location or lead")
    if start>end or end>=datetime.now(timezone.utc).date() or (end-start).days>30:
        raise ValueError("Use historical windows of at most 31 days")
    response=client.get(URL,params={"latitude":latitude,"longitude":longitude,"start_date":start.isoformat(),"end_date":end.isoformat(),"models":model,"timezone":"GMT","hourly":",".join(f"{v}_previous_day{l}" for l in leads for v in VARIABLES)})
    response.raise_for_status()
    payload=response.json()
    if payload.get("utc_offset_seconds")!=0:
        raise ValueError("Expected UTC")
    rows=parse(payload,station,model,leads)
    if any(not start<=datetime.fromisoformat(r[2]).date()<=end for r in rows):
        raise ValueError("Unexpected date")
    return rows

def save(conn,rows):
    conn.execute("""CREATE TABLE IF NOT EXISTS historical_hourly (
    station TEXT NOT NULL,model TEXT NOT NULL,valid_at TEXT NOT NULL,lead_days INTEGER NOT NULL,
    temperature REAL,precipitation REAL,PRIMARY KEY(station,model,valid_at,lead_days))""")
    with conn:
        conn.executemany("INSERT INTO historical_hourly VALUES (?,?,?,?,?,?) ON CONFLICT(station,model,valid_at,lead_days) DO UPDATE SET temperature=excluded.temperature,precipitation=excluded.precipitation",rows)

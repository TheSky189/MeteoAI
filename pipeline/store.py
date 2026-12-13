"""Local durable store; one transaction per ingestion batch."""
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

SCHEMA = """CREATE TABLE IF NOT EXISTS observations (
station TEXT NOT NULL, day TEXT NOT NULL, temp_min REAL, temp_max REAL,
temp_mean REAL, precipitation REAL, humidity REAL, precipitation_trace INTEGER NOT NULL,
source TEXT NOT NULL, retrieved_at TEXT NOT NULL, PRIMARY KEY(station, day))"""
FIELDS = ("station","day","temp_min","temp_max","temp_mean","precipitation","humidity","precipitation_trace","source")

def connect(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute(SCHEMA)
    return conn

def save(conn, rows):
    stamp = datetime.now(timezone.utc).isoformat()
    values = [tuple(row[k] for k in FIELDS)+(stamp,) for row in rows]
    with conn:
        conn.executemany("""INSERT INTO observations VALUES (?,?,?,?,?,?,?,?,?,?)
        ON CONFLICT(station,day) DO UPDATE SET temp_min=excluded.temp_min,
        temp_max=excluded.temp_max,temp_mean=excluded.temp_mean,
        precipitation=excluded.precipitation,humidity=excluded.humidity,
        precipitation_trace=excluded.precipitation_trace,source=excluded.source,
        retrieved_at=excluded.retrieved_at
        WHERE observations.temp_min IS NOT excluded.temp_min
        OR observations.temp_max IS NOT excluded.temp_max
        OR observations.temp_mean IS NOT excluded.temp_mean
        OR observations.precipitation IS NOT excluded.precipitation
        OR observations.humidity IS NOT excluded.humidity
        OR observations.precipitation_trace IS NOT excluded.precipitation_trace
        OR observations.source IS NOT excluded.source""", values)
    return len(values)

def latest(conn, station):
    return conn.execute("SELECT max(day) FROM observations WHERE station=?", (station,)).fetchone()[0]

"""Transactional mirror of local SQLite tables into PostgreSQL."""
import os
from contextlib import closing
from .store import connect

TABLES={
"observations":("station,day","station TEXT,day TEXT,temp_min DOUBLE PRECISION,temp_max DOUBLE PRECISION,temp_mean DOUBLE PRECISION,precipitation DOUBLE PRECISION,humidity DOUBLE PRECISION,precipitation_trace INTEGER,source TEXT,retrieved_at TEXT"),
"forecast_snapshots":("station,valid_day,retrieved_at,source,model","station TEXT,valid_day TEXT,retrieved_at TEXT,timezone TEXT,source TEXT,model TEXT,temp_max DOUBLE PRECISION,temp_min DOUBLE PRECISION,precipitation DOUBLE PRECISION,rain_probability DOUBLE PRECISION"),
"historical_hourly":("station,model,valid_at,lead_days","station TEXT,model TEXT,valid_at TEXT,lead_days INTEGER,temperature DOUBLE PRECISION,precipitation DOUBLE PRECISION")
}

def sync(source,target):
    for table,(pk,ddl) in TABLES.items():
        if not source.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(table,)).fetchone():
            continue
        columns=[part.split()[0] for part in ddl.split(",")]
        updates=",".join(f"{c}=EXCLUDED.{c}" for c in columns if c not in pk.split(","))
        with target.cursor() as cur:
            cur.execute(f"CREATE TABLE IF NOT EXISTS {table} ({ddl},PRIMARY KEY({pk}))")
            query=f"INSERT INTO {table} ({','.join(columns)}) VALUES ({','.join(['%s']*len(columns))}) ON CONFLICT ({pk}) DO UPDATE SET {updates}"
            rows=source.execute(f"SELECT {','.join(columns)} FROM {table}")
            while batch:=rows.fetchmany(1000):
                cur.executemany(query,batch)
    target.commit()

def main():
    import psycopg
    with closing(connect(os.getenv("WEATHER_DB","data/weather.sqlite3"))) as source, psycopg.connect(os.environ["DATABASE_URL"]) as target:
        sync(source,target)
if __name__=="__main__":
    main()

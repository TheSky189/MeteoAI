import argparse
from datetime import date
from contextlib import closing
import httpx
from .aemet import ranges
from .store import connect
from .previous_runs import download,save

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--station",required=True)
    p.add_argument("--latitude",required=True,type=float)
    p.add_argument("--longitude",required=True,type=float)
    p.add_argument("--start",required=True,type=date.fromisoformat)
    p.add_argument("--end",required=True,type=date.fromisoformat)
    p.add_argument("--model",default="gfs_seamless")
    p.add_argument("--db",default="data/weather.sqlite3")
    a=p.parse_args()
    with closing(connect(a.db)) as conn,httpx.Client(timeout=60) as client:
        for first,last in ranges(a.start,a.end):
            rows=download(client,a.station,a.latitude,a.longitude,first,last,a.model)
            save(conn,rows)
            print(f"{first} - {last}: {len(rows)} hourly lead records")
if __name__=="__main__":
    main()

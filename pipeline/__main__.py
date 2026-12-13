import argparse
import os
from datetime import date, timedelta
from contextlib import closing
import httpx
from .aemet import fetch, ranges
from .store import connect, latest, save

def main():
    parser = argparse.ArgumentParser(description="Ingest AEMET daily observations")
    parser.add_argument("--station", default="0200E")
    parser.add_argument("--start", type=date.fromisoformat)
    parser.add_argument("--end", type=date.fromisoformat, default=date.today()-timedelta(days=1))
    parser.add_argument("--db", default="data/weather.sqlite3")
    args = parser.parse_args()
    key = os.getenv("AEMET_API_KEY")
    if not key:
        parser.error("Set AEMET_API_KEY in the environment")
    if args.end >= date.today():
        parser.error("End must precede today")
    with closing(connect(args.db)) as conn, httpx.Client(timeout=45, follow_redirects=False) as client:
        last = latest(conn, args.station)
        start = args.start or (date.fromisoformat(last)-timedelta(days=7) if last else date(2022,1,1))
        if start > args.end:
            return
        for first, final in ranges(start, args.end):
            rows = fetch(client,args.station,first,final,key)
            print(f"{first} - {final}: {save(conn,rows)} observations")

if __name__ == "__main__":
    main()
